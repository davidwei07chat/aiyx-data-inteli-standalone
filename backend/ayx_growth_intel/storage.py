from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from threading import RLock
from pathlib import Path
from typing import Any

from .content_extractor import content_from_raw
from .content_quality import clean_plain_text, normalize_article_summary, parse_metric_count
from .models import Article, CollectionBatch, Comment, Metric, utc_now


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    platform TEXT DEFAULT '',
    url TEXT DEFAULT '',
    tags TEXT DEFAULT '[]',
    enabled INTEGER DEFAULT 1,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL,
    platform TEXT NOT NULL,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    summary TEXT DEFAULT '',
    author TEXT DEFAULT '',
    published_at TEXT DEFAULT '',
    content_status TEXT DEFAULT 'summary_only',
    sentiment TEXT DEFAULT 'neutral',
    risk_level TEXT DEFAULT 'low',
    heat_score REAL DEFAULT 0,
    matched_keywords TEXT DEFAULT '[]',
    matched_core_terms TEXT DEFAULT '[]',
    raw_json TEXT DEFAULT '{}',
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_url TEXT NOT NULL,
    platform TEXT NOT NULL,
    author TEXT DEFAULT '',
    content TEXT NOT NULL,
    published_at TEXT DEFAULT '',
    like_count INTEGER DEFAULT 0,
    sentiment TEXT DEFAULT 'neutral',
    raw_json TEXT DEFAULT '{}',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_url TEXT NOT NULL,
    platform TEXT NOT NULL,
    read_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    comment_count INTEGER DEFAULT 0,
    share_count INTEGER DEFAULT 0,
    heat_score REAL DEFAULT 0,
    collected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS content_chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_url TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    token_estimate INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    UNIQUE(article_url, chunk_index)
);

CREATE TABLE IF NOT EXISTS crawl_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    platforms TEXT DEFAULT '[]',
    core_terms TEXT DEFAULT '[]',
    start_date TEXT DEFAULT '',
    end_date TEXT DEFAULT '',
    status TEXT DEFAULT 'pending',
    result_count INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS report_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_type TEXT NOT NULL,
    report_date TEXT DEFAULT '',
    title TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    ai_status TEXT DEFAULT 'not_used',
    model TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
"""


class Repository:
    def __init__(self, database_path: str | Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = RLock()
        self.conn = sqlite3.connect(self.database_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)
        self._ensure_migrations()
        self._mark_stale_jobs_interrupted()
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def _ensure_migrations(self) -> None:
        source_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(sources)").fetchall()
        }
        if "tags" not in source_columns:
            self.conn.execute("ALTER TABLE sources ADD COLUMN tags TEXT DEFAULT '[]'")
        self.conn.execute(
            """
            UPDATE articles
            SET platform = COALESCE((SELECT name FROM sources s WHERE s.id = articles.source_id), platform),
                author = CASE
                    WHEN COALESCE(author, '') = '' THEN COALESCE((SELECT name FROM sources s WHERE s.id = articles.source_id), platform)
                    ELSE author
                END,
                summary = CASE WHEN COALESCE(summary, '') = '' THEN title ELSE summary END
            WHERE EXISTS (SELECT 1 FROM sources s WHERE s.id = articles.source_id)
            """
        )
        self.conn.execute(
            """
            UPDATE metrics
            SET platform = COALESCE((SELECT platform FROM articles a WHERE a.url = metrics.article_url), platform)
            WHERE EXISTS (SELECT 1 FROM articles a WHERE a.url = metrics.article_url)
            """
        )
        self.conn.execute(
            """
            UPDATE comments
            SET platform = COALESCE((SELECT platform FROM articles a WHERE a.url = comments.article_url), platform)
            WHERE EXISTS (SELECT 1 FROM articles a WHERE a.url = comments.article_url)
            """
        )

    def _mark_stale_jobs_interrupted(self) -> None:
        self.conn.execute(
            """
            UPDATE crawl_jobs
            SET status='interrupted', updated_at=?
            WHERE status='running'
            """,
            (utc_now(),),
        )

    def upsert_source(self, source_id: str, name: str, type_: str, platform: str, url: str, tags: list[str] | None = None) -> None:
        with self.lock:
            self.conn.execute(
                """
                INSERT INTO sources (id, name, type, platform, url, tags, enabled, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,
                    type=excluded.type,
                    platform=excluded.platform,
                    url=excluded.url,
                    tags=excluded.tags,
                    updated_at=excluded.updated_at
                """,
                (source_id, name, type_, platform, url, json.dumps(tags or [], ensure_ascii=False), utc_now()),
            )
            self.conn.commit()

    def save_batch(self, batch: CollectionBatch) -> int:
        saved = 0
        now = utc_now()
        summary_metric_by_url: dict[str, int] = {}
        with self.lock:
            for article in batch.articles:
                if not article.title.strip() or not article.url.strip():
                    continue
                summary_metric = parse_metric_count(article.summary)
                if summary_metric:
                    summary_metric_by_url[article.url] = summary_metric
                article.content = clean_plain_text(article.content)
                article.summary = normalize_article_summary(article.title, article.summary) or article.title
                article.author = article.author or article.platform
                self.conn.execute(
                    """
                    INSERT INTO articles (
                        source_id, platform, title, url, summary, author, published_at,
                        content_status, raw_json, first_seen_at, last_seen_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(url) DO UPDATE SET
                        title=excluded.title,
                        summary=excluded.summary,
                        author=excluded.author,
                        published_at=excluded.published_at,
                        content_status=excluded.content_status,
                        last_seen_at=excluded.last_seen_at,
                        raw_json=excluded.raw_json
                    """,
                    (
                        article.source_id,
                        article.platform,
                        article.title,
                        article.url,
                        article.summary,
                        article.author,
                        article.published_at,
                        article.content_status,
                        json.dumps(article.raw, ensure_ascii=False),
                        now,
                        now,
                    ),
                )
                if article.content:
                    self.conn.execute(
                        """
                        INSERT INTO content_chunks (
                            article_url, chunk_index, content, token_estimate, created_at
                        )
                        VALUES (?, 0, ?, ?, ?)
                        ON CONFLICT(article_url, chunk_index) DO UPDATE SET
                            content=excluded.content,
                            token_estimate=excluded.token_estimate,
                            created_at=excluded.created_at
                        """,
                        (
                            article.url,
                            article.content[:12_000],
                            max(len(article.content) // 4, 1),
                            now,
                        ),
                    )
                saved += 1
            for comment in batch.comments:
                if comment.content.strip():
                    self.conn.execute(
                        """
                        INSERT INTO comments (
                            article_url, platform, author, content, published_at,
                            like_count, raw_json, created_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            comment.article_url,
                            comment.platform,
                            comment.author,
                            comment.content,
                            comment.published_at,
                            comment.like_count,
                            json.dumps(comment.raw, ensure_ascii=False),
                            now,
                        ),
                    )
            for metric in batch.metrics:
                summary_metric = summary_metric_by_url.get(metric.article_url, 0)
                if summary_metric and not any((metric.read_count, metric.like_count, metric.comment_count, metric.share_count)):
                    metric.read_count = summary_metric
                self.conn.execute(
                    """
                    INSERT INTO metrics (
                        article_url, platform, read_count, like_count,
                        comment_count, share_count, collected_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        metric.article_url,
                        metric.platform,
                        metric.read_count,
                        metric.like_count,
                        metric.comment_count,
                        metric.share_count,
                        metric.collected_at,
                    ),
                )
            self.conn.commit()
        return saved

    def update_article_analysis(
        self,
        url: str,
        sentiment: str,
        risk_level: str,
        heat_score: float,
        matched_keywords: list[str],
        matched_core_terms: list[str],
    ) -> None:
        with self.lock:
            self.conn.execute(
                """
                UPDATE articles
                SET sentiment=?, risk_level=?, heat_score=?,
                    matched_keywords=?, matched_core_terms=?
                WHERE url=?
                """,
                (
                    sentiment,
                    risk_level,
                    heat_score,
                    json.dumps(matched_keywords, ensure_ascii=False),
                    json.dumps(matched_core_terms, ensure_ascii=False),
                    url,
                ),
            )
            self.conn.commit()

    def latest_articles(self, limit: int = 100, days: int = 15, offset: int = 0, query: str = "") -> list[dict[str, Any]]:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        where = "WHERE datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) >= datetime(?)"
        params: list[Any] = [cutoff]
        if query.strip():
            term = f"%{query.strip().lower()}%"
            where += """
            AND (
                lower(COALESCE(a.source_id, '')) LIKE ?
                OR lower(COALESCE(a.platform, '')) LIKE ?
                OR lower(COALESCE(a.title, '')) LIKE ?
                OR lower(COALESCE(a.summary, '')) LIKE ?
                OR lower(COALESCE(a.author, '')) LIKE ?
                OR lower(COALESCE(a.matched_keywords, '')) LIKE ?
                OR lower(COALESCE(a.matched_core_terms, '')) LIKE ?
                OR lower(COALESCE(a.url, '')) LIKE ?
                OR EXISTS (
                    SELECT 1 FROM sources s
                    WHERE s.id = a.source_id
                      AND (
                        lower(COALESCE(s.name, '')) LIKE ?
                        OR lower(COALESCE(s.tags, '')) LIKE ?
                      )
                )
                OR EXISTS (
                    SELECT 1 FROM content_chunks cc
                    WHERE cc.article_url = a.url AND lower(COALESCE(cc.content, '')) LIKE ?
                )
            )
            """
            params.extend([term] * 11)
        params.extend([limit, offset])
        rows = self.conn.execute(
            f"""
            SELECT
                a.id, a.source_id, a.platform, a.title, a.url, a.summary, a.author,
                a.published_at, a.sentiment, a.risk_level, a.heat_score,
                a.matched_keywords, a.matched_core_terms, a.raw_json, a.last_seen_at,
                COALESCE((
                    SELECT group_concat(content, char(10) || char(10))
                    FROM (
                        SELECT content FROM content_chunks cc
                        WHERE cc.article_url = a.url
                        ORDER BY chunk_index
                    )
                ), '') AS content,
                COALESCE((SELECT read_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS read_count,
                COALESCE((SELECT like_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS like_count,
                COALESCE((SELECT comment_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS comment_count,
                COALESCE((SELECT share_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS share_count
            FROM articles a
            {where}
            ORDER BY datetime(a.last_seen_at) DESC, datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) DESC
            LIMIT ? OFFSET ?
            """,
            tuple(params),
        ).fetchall()
        values = [dict(row) for row in rows]
        for row in values:
            original_summary = str(row.get("summary", ""))
            summary_metric = parse_metric_count(original_summary)
            if summary_metric and not any((row.get("read_count"), row.get("like_count"), row.get("comment_count"), row.get("share_count"))):
                row["read_count"] = summary_metric
            row["summary"] = normalize_article_summary(str(row.get("title", "")), original_summary)
            content = clean_plain_text(str(row.get("content", "")))
            if not content:
                try:
                    raw = json.loads(str(row.get("raw_json", "{}") or "{}"))
                except json.JSONDecodeError:
                    raw = {}
                if isinstance(raw, dict):
                    content = content_from_raw(raw)
            row["content"] = content
            if not row["summary"] and content:
                row["summary"] = content[:360]
        return values

    def latest_article_signals(self, limit: int = 300, days: int = 15) -> list[dict[str, Any]]:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        rows = self.conn.execute(
            """
            SELECT
                a.id, a.source_id, a.platform, a.title, a.url, a.summary,
                a.published_at, a.sentiment, a.risk_level, a.heat_score,
                a.matched_keywords, a.matched_core_terms, a.raw_json, a.last_seen_at,
                COALESCE((SELECT read_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS read_count,
                COALESCE((SELECT like_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS like_count,
                COALESCE((SELECT comment_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS comment_count,
                COALESCE((SELECT share_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS share_count
            FROM articles a
            WHERE datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) >= datetime(?)
            ORDER BY datetime(a.last_seen_at) DESC, datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) DESC
            LIMIT ?
            """,
            (cutoff, limit),
        ).fetchall()
        return [dict(row) for row in rows]

    def overview(self) -> dict[str, Any]:
        row = self.conn.execute(
            """
            SELECT
                COUNT(*) AS articles,
                SUM(CASE WHEN risk_level='high' THEN 1 ELSE 0 END) AS high_risk,
                SUM(CASE WHEN risk_level='medium' THEN 1 ELSE 0 END) AS medium_risk,
                SUM(CASE WHEN sentiment='negative' THEN 1 ELSE 0 END) AS negative
            FROM articles
            """
        ).fetchone()
        platforms = self.conn.execute(
            "SELECT platform, COUNT(*) AS count FROM articles GROUP BY platform ORDER BY count DESC"
        ).fetchall()
        return {
            "articles": row["articles"] or 0,
            "high_risk": row["high_risk"] or 0,
            "medium_risk": row["medium_risk"] or 0,
            "negative": row["negative"] or 0,
            "platforms": [dict(item) for item in platforms],
        }

    def create_job(self, payload: dict[str, Any]) -> int:
        now = utc_now()
        with self.lock:
            cur = self.conn.execute(
                """
                INSERT INTO crawl_jobs (query, platforms, core_terms, start_date, end_date, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload.get("query", ""),
                    json.dumps(payload.get("platforms", []), ensure_ascii=False),
                    json.dumps(payload.get("core_terms", []), ensure_ascii=False),
                    payload.get("start_date", ""),
                    payload.get("end_date", ""),
                    payload.get("status", "running"),
                    now,
                    now,
                ),
            )
            self.conn.commit()
            return int(cur.lastrowid)

    def finish_job(self, job_id: int, status: str, result_count: int) -> None:
        with self.lock:
            self.conn.execute(
                """
                UPDATE crawl_jobs
                SET status=?, result_count=?, updated_at=?
                WHERE id=?
                """,
                (status, result_count, utc_now(), job_id),
            )
            self.conn.commit()

    def latest_jobs(self, limit: int = 10) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT id, query, platforms, core_terms, start_date, end_date, status, result_count, created_at, updated_at
            FROM crawl_jobs
            ORDER BY datetime(created_at) DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def sync_supabase_snapshot(self) -> dict[str, Any]:
        if os.environ.get("DATABASE_BACKEND", "").lower() != "supabase" or not os.environ.get("SUPABASE_DB_URL"):
            return {"enabled": False}
        script = Path(__file__).resolve().parents[2] / "scripts" / "sync_supabase.py"
        if not script.exists():
            return {"enabled": True, "ok": False, "error": "sync script missing"}
        try:
            result = subprocess.run(
                [sys.executable, str(script), "--sqlite", str(self.database_path)],
                cwd=script.parents[1],
                capture_output=True,
                text=True,
                timeout=120,
            )
        except Exception as exc:
            return {"enabled": True, "ok": False, "error": str(exc)}
        if result.returncode != 0:
            return {"enabled": True, "ok": False, "error": (result.stderr or result.stdout)[-500:]}
        counts = {}
        for line in result.stdout.splitlines():
            if "=" in line:
                key, value = line.split("=", 1)
                counts[key] = int(value) if value.isdigit() else value
        return {"enabled": True, "ok": True, "counts": counts}

    def save_report_run(
        self,
        report_type: str,
        report_date: str,
        title: str,
        payload: dict[str, Any],
        ai_status: str,
        model: str = "",
    ) -> int:
        with self.lock:
            cur = self.conn.execute(
                """
                INSERT INTO report_runs (
                    report_type, report_date, title, payload_json, ai_status, model, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    report_type,
                    report_date,
                    title,
                    json.dumps(payload, ensure_ascii=False),
                    ai_status,
                    model,
                    utc_now(),
                ),
            )
            self.conn.commit()
            return int(cur.lastrowid)
