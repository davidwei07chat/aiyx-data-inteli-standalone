from __future__ import annotations

import json
import hashlib
import os
import sqlite3
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from threading import RLock
from pathlib import Path
from typing import Any

from .content_extractor import content_from_raw
from .content_quality import clean_plain_text, normalize_article_summary
from .models import Article, CollectionBatch, Comment, Metric, utc_now


def _json_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    try:
        parsed = json.loads(str(value or "[]"))
    except json.JSONDecodeError:
        return []
    return [str(item) for item in parsed] if isinstance(parsed, list) else []


def risk_rank(value: Any) -> int:
    return {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(str(value), 0)


def _event_recommendations(risk: str, platform: str) -> list[str]:
    if risk in {"high", "critical"}:
        return ["核验原始来源与品牌内部事实", "跟踪未来24小时声量、情绪和新增证据", "由公关、客服和业务负责人确认回应口径"]
    return [f"继续观察{platform or '主要平台'}变化", "补充用户原话和多源证据", "在下一次日报中复盘是否升级"]


def _observed_metric_trend(conn: sqlite3.Connection, article_urls: list[str]) -> str:
    """Return a trend only when the source supplied two comparable metric snapshots."""
    urls = [url for url in article_urls if url]
    if not urls:
        return "待观察"
    placeholders = ", ".join("?" for _ in urls)
    rows = conn.execute(
        f"""
        SELECT article_url, metric_values
        FROM metrics
        WHERE article_url IN ({placeholders})
          AND COALESCE(metric_values, '') NOT IN ('', '{{}}')
        ORDER BY article_url, datetime(collected_at)
        """,
        tuple(urls),
    ).fetchall()
    history: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        try:
            values = json.loads(str(row["metric_values"]))
        except json.JSONDecodeError:
            continue
        if isinstance(values, dict):
            history.setdefault(str(row["article_url"]), []).append(values)

    increases = decreases = 0
    for snapshots in history.values():
        if len(snapshots) < 2:
            continue
        first, latest = snapshots[0], snapshots[-1]
        for key in set(first).intersection(latest):
            if not isinstance(first[key], (int, float)) or not isinstance(latest[key], (int, float)):
                continue
            if latest[key] > first[key]:
                increases += 1
            elif latest[key] < first[key]:
                decreases += 1
    if increases > decreases:
        return "上升"
    if decreases > increases:
        return "回落"
    return "待观察"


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
    author_provided INTEGER DEFAULT 0,
    published_at TEXT DEFAULT '',
    content_status TEXT DEFAULT 'summary_only',
    sentiment TEXT DEFAULT 'neutral',
    risk_level TEXT DEFAULT 'low',
    heat_score REAL DEFAULT 0,
    matched_keywords TEXT DEFAULT '[]',
    matched_core_terms TEXT DEFAULT '[]',
    matched_frequency_groups TEXT DEFAULT '[]',
    matched_frequency_tags TEXT DEFAULT '[]',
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
    metric_values TEXT DEFAULT '{}',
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

CREATE TABLE IF NOT EXISTS runtime_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    level TEXT NOT NULL,
    component TEXT NOT NULL,
    event TEXT NOT NULL,
    message TEXT NOT NULL,
    job_id INTEGER,
    source_id TEXT DEFAULT '',
    details_json TEXT DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_runtime_logs_created_at ON runtime_logs(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_runtime_logs_job_source ON runtime_logs(job_id, source_id);

CREATE TABLE IF NOT EXISTS intelligence_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fingerprint TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    industry TEXT DEFAULT '综合市场',
    risk_level TEXT DEFAULT 'low',
    status TEXT DEFAULT 'monitoring',
    stage TEXT DEFAULT '监控',
    trend TEXT DEFAULT '稳定',
    summary TEXT DEFAULT '',
    article_count INTEGER DEFAULT 0,
    source_count INTEGER DEFAULT 0,
    lead_article_url TEXT DEFAULT '',
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    recommendations_json TEXT DEFAULT '[]',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS intelligence_event_articles (
    event_id INTEGER NOT NULL,
    article_url TEXT NOT NULL,
    PRIMARY KEY (event_id, article_url),
    FOREIGN KEY (event_id) REFERENCES intelligence_events(id) ON DELETE CASCADE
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
        metric_columns = {row["name"] for row in self.conn.execute("PRAGMA table_info(metrics)").fetchall()}
        if "metric_values" not in metric_columns:
            self.conn.execute("ALTER TABLE metrics ADD COLUMN metric_values TEXT DEFAULT '{}'")
        article_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(articles)").fetchall()
        }
        if "author_provided" not in article_columns:
            self.conn.execute("ALTER TABLE articles ADD COLUMN author_provided INTEGER DEFAULT 0")
            self.conn.execute(
                """
                UPDATE articles
                SET author_provided=1
                WHERE trim(COALESCE(json_extract(raw_json, '$.author'), '')) <> ''
                """
            )
        if "matched_frequency_groups" not in article_columns:
            self.conn.execute("ALTER TABLE articles ADD COLUMN matched_frequency_groups TEXT DEFAULT '[]'")
        if "matched_frequency_tags" not in article_columns:
            self.conn.execute("ALTER TABLE articles ADD COLUMN matched_frequency_tags TEXT DEFAULT '[]'")
        event_columns = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(intelligence_events)").fetchall()
        }
        if "lead_article_url" not in event_columns:
            self.conn.execute("ALTER TABLE intelligence_events ADD COLUMN lead_article_url TEXT DEFAULT ''")
        # Historical rows without source-field provenance cannot be used as metadata.
        self.conn.execute("DELETE FROM metrics WHERE COALESCE(metric_values, '') IN ('', '{}')")
        self.conn.execute(
            """
            DELETE FROM intelligence_event_articles
            WHERE article_url IN (
                SELECT url FROM articles
                WHERE json_extract(raw_json, '$.crawl_count') IS NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            DELETE FROM content_chunks
            WHERE article_url IN (
                SELECT url FROM articles
                WHERE json_extract(raw_json, '$.crawl_count') IS NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            DELETE FROM comments
            WHERE article_url IN (
                SELECT url FROM articles
                WHERE json_extract(raw_json, '$.crawl_count') IS NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            DELETE FROM metrics
            WHERE article_url IN (
                SELECT url FROM articles
                WHERE json_extract(raw_json, '$.crawl_count') IS NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            DELETE FROM articles
            WHERE json_extract(raw_json, '$.crawl_count') IS NOT NULL
            """
        )
        self.conn.execute(
            """
            UPDATE articles
            SET summary=''
            WHERE trim(COALESCE(summary, '')) = trim(COALESCE(title, ''))
            """
        )
        for row in self.conn.execute(
            "SELECT url, summary FROM articles WHERE summary LIKE '%关于我们%网站声明%联系方式%'"
        ).fetchall():
            self.conn.execute(
                "UPDATE articles SET summary=? WHERE url=?",
                (normalize_article_summary("", str(row["summary"])), row["url"]),
            )
        for row in self.conn.execute(
            "SELECT id, content FROM content_chunks WHERE content LIKE '%关于我们%网站声明%联系方式%'"
        ).fetchall():
            self.conn.execute(
                "UPDATE content_chunks SET content=? WHERE id=?",
                (clean_plain_text(str(row["content"])), row["id"]),
            )
        self.conn.execute(
            """
            UPDATE articles
            SET platform = COALESCE((SELECT name FROM sources s WHERE s.id = articles.source_id), platform),
                author = CASE
                    WHEN COALESCE(author, '') = '' THEN COALESCE((SELECT name FROM sources s WHERE s.id = articles.source_id), platform)
                    ELSE author
                END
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

    def record_runtime_log(
        self,
        level: str,
        component: str,
        event: str,
        message: str,
        job_id: int | None = None,
        source_id: str = "",
        details: dict[str, Any] | None = None,
    ) -> None:
        with self.lock:
            self.conn.execute(
                """
                INSERT INTO runtime_logs (created_at, level, component, event, message, job_id, source_id, details_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (utc_now(), level, component, event, message, job_id, source_id, json.dumps(details or {}, ensure_ascii=False)),
            )
            self.conn.commit()
        self._mirror_runtime_log_to_postgres(
            level, component, event, message, job_id, source_id, details or {}
        )

    def _mirror_runtime_log_to_postgres(
        self,
        level: str,
        component: str,
        event: str,
        message: str,
        job_id: int | None,
        source_id: str,
        details: dict[str, Any],
    ) -> None:
        """Best-effort cloud log mirror; local SQLite logging must never depend on it."""
        database_url = os.environ.get("DATABASE_URL", "").strip()
        if not database_url:
            return
        try:
            import psycopg2

            with psycopg2.connect(database_url, connect_timeout=5) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        CREATE TABLE IF NOT EXISTS aiyx_runtime_logs (
                            id BIGSERIAL PRIMARY KEY,
                            created_at TIMESTAMPTZ NOT NULL,
                            level TEXT NOT NULL,
                            component TEXT NOT NULL,
                            event TEXT NOT NULL,
                            message TEXT NOT NULL,
                            job_id BIGINT,
                            source_id TEXT NOT NULL DEFAULT '',
                            details_json JSONB NOT NULL DEFAULT '{}'::jsonb
                        )
                        """
                    )
                    cursor.execute(
                        """
                        INSERT INTO aiyx_runtime_logs
                        (created_at, level, component, event, message, job_id, source_id, details_json)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                        """,
                        (utc_now(), level, component, event, message, job_id, source_id, json.dumps(details, ensure_ascii=False)),
                    )
        except Exception:
            # A remote observability target must not interfere with collection or the local audit trail.
            return

    def latest_runtime_logs(
        self,
        limit: int = 100,
        level: str = "",
        source_id: str = "",
        job_id: int | None = None,
    ) -> list[dict[str, Any]]:
        where = "WHERE 1=1"
        params: list[Any] = []
        if level in {"INFO", "WARNING", "ERROR"}:
            where += " AND level=?"
            params.append(level)
        if source_id.strip():
            where += " AND source_id=?"
            params.append(source_id.strip())
        if job_id is not None:
            where += " AND job_id=?"
            params.append(job_id)
        params.append(max(1, min(limit, 500)))
        rows = self.conn.execute(
            f"""
            SELECT id, created_at, level, component, event, message, job_id, source_id, details_json
            FROM runtime_logs
            {where}
            ORDER BY id DESC
            LIMIT ?
            """,
            tuple(params),
        ).fetchall()
        values = [dict(row) for row in rows]
        for row in values:
            try:
                row["details"] = json.loads(str(row.pop("details_json") or "{}"))
            except json.JSONDecodeError:
                row["details"] = {}
        return values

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
        with self.lock:
            for article in batch.articles:
                if not article.title.strip() or not article.url.strip():
                    continue
                article.content = clean_plain_text(article.content)
                article.summary = normalize_article_summary(article.title, article.summary)
                author_provided = bool(article.author.strip())
                article.author = article.author or article.platform
                self.conn.execute(
                    """
                    INSERT INTO articles (
                        source_id, platform, title, url, summary, author, author_provided, published_at,
                        content_status, raw_json, first_seen_at, last_seen_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(url) DO UPDATE SET
                        title=excluded.title,
                        summary=excluded.summary,
                        author=excluded.author,
                        author_provided=excluded.author_provided,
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
                        int(author_provided),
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
                if not metric.values:
                    continue
                self.conn.execute(
                    """
                    INSERT INTO metrics (
                        article_url, platform, read_count, like_count,
                        comment_count, share_count, metric_values, collected_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        metric.article_url,
                        metric.platform,
                        metric.read_count,
                        metric.like_count,
                        metric.comment_count,
                        metric.share_count,
                        json.dumps(metric.values, ensure_ascii=False),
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
        matched_frequency_groups: list[str] | None = None,
        matched_frequency_tags: list[str] | None = None,
    ) -> None:
        with self.lock:
            self.conn.execute(
                """
                UPDATE articles
                SET sentiment=?, risk_level=?, heat_score=?,
                    matched_keywords=?, matched_core_terms=?,
                    matched_frequency_groups=?, matched_frequency_tags=?
                WHERE url=?
                """,
                (
                    sentiment,
                    risk_level,
                    heat_score,
                    json.dumps(matched_keywords, ensure_ascii=False),
                    json.dumps(matched_core_terms, ensure_ascii=False),
                    json.dumps(matched_frequency_groups or [], ensure_ascii=False),
                    json.dumps(matched_frequency_tags or [], ensure_ascii=False),
                    url,
                ),
            )
            self.conn.commit()

    def latest_articles(
        self,
        limit: int = 100,
        days: int = 15,
        offset: int = 0,
        query: str = "",
        risk_level: str = "",
        sentiment: str = "",
        article_urls: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        where = "WHERE 1=1"
        params: list[Any] = []
        if days > 0:
            where += " AND datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) >= datetime(?)"
            params.append(cutoff)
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
                OR lower(COALESCE(a.matched_frequency_groups, '')) LIKE ?
                OR lower(COALESCE(a.matched_frequency_tags, '')) LIKE ?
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
            params.extend([term] * 13)
        if risk_level in {"low", "medium", "high", "critical"}:
            where += " AND a.risk_level=?"
            params.append(risk_level)
        if sentiment in {"positive", "neutral", "negative"}:
            where += " AND a.sentiment=?"
            params.append(sentiment)
        if article_urls:
            placeholders = ", ".join("?" for _ in article_urls)
            where += f" AND a.url IN ({placeholders})"
            params.extend(article_urls)
        params.extend([limit, offset])
        rows = self.conn.execute(
            f"""
            SELECT
                a.id, a.source_id, a.platform, a.title, a.url, a.summary, a.author,
                a.published_at, a.sentiment, a.risk_level, a.heat_score,
                a.matched_keywords, a.matched_core_terms, a.matched_frequency_groups,
                a.matched_frequency_tags, a.raw_json, a.last_seen_at,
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
                COALESCE((SELECT share_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS share_count,
                COALESCE((SELECT metric_values FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), '{{}}') AS metric_values
            FROM articles a
            {where}
            ORDER BY datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) DESC,
                     datetime(a.last_seen_at) DESC
            LIMIT ? OFFSET ?
            """,
            tuple(params),
        ).fetchall()
        values = [dict(row) for row in rows]
        for row in values:
            row["matched_frequency_groups"] = _json_list(row.get("matched_frequency_groups"))
            row["matched_frequency_tags"] = _json_list(row.get("matched_frequency_tags"))
            original_summary = str(row.get("summary", ""))
            row["summary"] = normalize_article_summary(str(row.get("title", "")), original_summary)
            try:
                row["source_metrics"] = json.loads(str(row.get("metric_values", "{}") or "{}"))
            except json.JSONDecodeError:
                row["source_metrics"] = {}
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

    def event_evidence_articles(self, event_id: int) -> list[dict[str, Any]]:
        exists = self.conn.execute(
            "SELECT 1 FROM intelligence_events WHERE id=?", (event_id,)
        ).fetchone()
        if not exists:
            return []
        urls = [
            str(row["article_url"])
            for row in self.conn.execute(
                "SELECT article_url FROM intelligence_event_articles WHERE event_id=? ORDER BY article_url",
                (event_id,),
            ).fetchall()
            if row["article_url"]
        ]
        return self.latest_articles(limit=max(len(urls), 1), days=0, article_urls=urls)

    def latest_article_signals(self, limit: int = 300, days: int = 15) -> list[dict[str, Any]]:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        rows = self.conn.execute(
            """
            SELECT
                a.id, a.source_id, a.platform, a.title, a.url, a.summary,
                a.published_at, a.sentiment, a.risk_level, a.heat_score,
                a.matched_keywords, a.matched_core_terms, a.matched_frequency_groups,
                a.matched_frequency_tags, a.raw_json, a.last_seen_at,
                COALESCE((SELECT read_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS read_count,
                COALESCE((SELECT like_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS like_count,
                COALESCE((SELECT comment_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS comment_count,
                COALESCE((SELECT share_count FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), 0) AS share_count,
                COALESCE((SELECT metric_values FROM metrics m WHERE m.article_url=a.url ORDER BY m.collected_at DESC LIMIT 1), '{}') AS metric_values
            FROM articles a
            WHERE datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) >= datetime(?)
            ORDER BY datetime(a.last_seen_at) DESC, datetime(COALESCE(NULLIF(a.published_at, ''), a.last_seen_at)) DESC
            LIMIT ?
            """,
            (cutoff, limit),
        ).fetchall()
        return [dict(row) for row in rows]

    def refresh_intelligence_events(self, days: int = 30, limit: int = 500) -> list[dict[str, Any]]:
        """Build a small, explainable event index from scored articles."""
        rows = self.latest_article_signals(max(1, min(limit, 1000)), max(1, min(days, 90)))
        groups: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            title = " ".join(str(row.get("title", "")).lower().split())
            terms = _json_list(row.get("matched_core_terms"))
            key_text = "|".join(terms[:3]) + "|" + title[:48]
            fingerprint = hashlib.sha1(key_text.encode("utf-8")).hexdigest()[:16]
            groups.setdefault(fingerprint, []).append(row)

        now = utc_now()
        with self.lock:
            for fingerprint, items in groups.items():
                ranked = sorted(items, key=lambda item: (risk_rank(item.get("risk_level")), float(item.get("heat_score") or 0)), reverse=True)
                lead = ranked[0]
                risk = str(lead.get("risk_level") or "low")
                count = len(items)
                source_count = len({str(item.get("source_id") or item.get("platform") or "") for item in items})
                trend = _observed_metric_trend(self.conn, [str(item.get("url") or "") for item in items])
                stage = "预警" if risk in {"high", "critical"} else ("跟踪" if count > 1 else "监控")
                status = "alert" if risk in {"high", "critical"} else "monitoring"
                summary = str(lead.get("summary") or lead.get("title") or "")[:360]
                recommendations = _event_recommendations(risk, str(lead.get("platform") or ""))
                self.conn.execute(
                    """
                    INSERT INTO intelligence_events (
                        fingerprint, title, industry, risk_level, status, stage, trend, summary,
                        article_count, source_count, lead_article_url, first_seen_at, last_seen_at, recommendations_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(fingerprint) DO UPDATE SET
                        title=excluded.title, risk_level=excluded.risk_level, stage=excluded.stage,
                        trend=excluded.trend, summary=excluded.summary, article_count=excluded.article_count,
                        source_count=excluded.source_count, lead_article_url=excluded.lead_article_url,
                        last_seen_at=excluded.last_seen_at,
                        recommendations_json=excluded.recommendations_json, updated_at=excluded.updated_at
                    """,
                    (fingerprint, str(lead.get("title") or "未命名事件"), "综合市场", risk, status, stage, trend, summary,
                     count, source_count, str(lead.get("url") or ""),
                     min(str(item.get("published_at") or item.get("last_seen_at") or now) for item in items),
                     max(str(item.get("last_seen_at") or now) for item in items), json.dumps(recommendations, ensure_ascii=False), now),
                )
                event_id = self.conn.execute("SELECT id FROM intelligence_events WHERE fingerprint=?", (fingerprint,)).fetchone()[0]
                for item in items:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO intelligence_event_articles (event_id, article_url) VALUES (?, ?)",
                        (event_id, item.get("url", "")),
                    )
            self.conn.commit()
        return self.list_intelligence_events(days=days, limit=limit)

    def list_intelligence_events(self, days: int = 30, limit: int = 30) -> list[dict[str, Any]]:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=max(1, days))).isoformat()
        rows = self.conn.execute(
            """
            SELECT
                e.id, e.title, e.industry, e.risk_level, e.status, e.stage, e.trend, e.summary,
                e.article_count, e.source_count, e.first_seen_at, e.last_seen_at, e.recommendations_json, e.updated_at,
                COALESCE(lead.url, '') AS lead_url,
                COALESCE(lead.source_id, '') AS lead_source_id,
                COALESCE(lead.platform, '') AS lead_platform,
                CASE WHEN COALESCE(lead.author_provided, 0) = 1 THEN COALESCE(lead.author, '') ELSE '' END AS lead_author,
                COALESCE(lead.published_at, '') AS lead_published_at
            FROM intelligence_events e
            JOIN articles lead ON lead.url = COALESCE(
                NULLIF(e.lead_article_url, ''),
                (SELECT article_url FROM intelligence_event_articles WHERE event_id=e.id ORDER BY article_url LIMIT 1)
            )
            WHERE datetime(e.last_seen_at) >= datetime(?)
            ORDER BY datetime(COALESCE(NULLIF(lead.published_at, ''), e.last_seen_at)) DESC,
                     datetime(e.last_seen_at) DESC
            LIMIT ?
            """, (cutoff, max(1, min(limit, 100)))
        ).fetchall()
        values = [dict(row) for row in rows]
        for value in values:
            value["recommendations"] = _json_list(value.pop("recommendations_json", "[]"))
            value["evidence_urls"] = [item[0] for item in self.conn.execute(
                "SELECT article_url FROM intelligence_event_articles WHERE event_id=? LIMIT 8", (value["id"],)
            ).fetchall()]
        return values

    def intelligence_event_summary(self, days: int = 30) -> dict[str, int]:
        """Return counts only for events with a traceable lead article."""
        cutoff = (datetime.now(timezone.utc) - timedelta(days=max(1, days))).isoformat()
        row = self.conn.execute(
            """
            SELECT
                COUNT(*) AS events,
                SUM(CASE WHEN e.status <> 'resolved' THEN 1 ELSE 0 END) AS active_events
            FROM intelligence_events e
            JOIN articles lead ON lead.url = COALESCE(
                NULLIF(e.lead_article_url, ''),
                (SELECT article_url FROM intelligence_event_articles WHERE event_id=e.id ORDER BY article_url LIMIT 1)
            )
            WHERE datetime(e.last_seen_at) >= datetime(?)
            """,
            (cutoff,),
        ).fetchone()
        return {
            "events": row["events"] or 0,
            "active_events": row["active_events"] or 0,
        }

    def update_intelligence_event_status(self, event_id: int, status: str) -> bool:
        if status not in {"alert", "monitoring", "resolved"}:
            return False
        with self.lock:
            cur = self.conn.execute("UPDATE intelligence_events SET status=?, updated_at=? WHERE id=?", (status, utc_now(), event_id))
            self.conn.commit()
        return cur.rowcount > 0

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
