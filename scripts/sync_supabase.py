from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

import psycopg2
from psycopg2.extras import Json, execute_values


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ENV = ROOT / "config" / ".env"
DEFAULT_SQLITE = ROOT / "data" / "ayx_growth_intel.db"

SCHEMA_SQL = """
create extension if not exists pg_trgm;

create table if not exists sources (
    id text primary key,
    name text not null,
    type text not null,
    platform text default '',
    url text default '',
    tags jsonb not null default '[]'::jsonb,
    enabled boolean not null default true,
    updated_at timestamptz not null default now()
);

create table if not exists articles (
    id bigint primary key,
    source_id text not null references sources(id) on update cascade,
    platform text not null,
    title text not null,
    url text not null unique,
    summary text default '',
    author text default '',
    published_at timestamptz,
    content_status text default 'summary_only',
    sentiment text default 'neutral',
    risk_level text default 'low',
    heat_score numeric default 0,
    tags jsonb not null default '[]'::jsonb,
    matched_keywords jsonb not null default '[]'::jsonb,
    matched_core_terms jsonb not null default '[]'::jsonb,
    raw_json jsonb not null default '{}'::jsonb,
    first_seen_at timestamptz not null,
    last_seen_at timestamptz not null
);

create table if not exists metrics (
    id bigint primary key,
    article_url text not null references articles(url) on update cascade on delete cascade,
    platform text not null,
    read_count integer not null default 0,
    like_count integer not null default 0,
    comment_count integer not null default 0,
    share_count integer not null default 0,
    heat_score numeric not null default 0,
    collected_at timestamptz not null
);

create table if not exists comments (
    id bigint primary key,
    article_url text not null references articles(url) on update cascade on delete cascade,
    platform text not null,
    author text default '',
    content text not null,
    published_at timestamptz,
    like_count integer not null default 0,
    sentiment text default 'neutral',
    raw_json jsonb not null default '{}'::jsonb,
    created_at timestamptz not null
);

create table if not exists content_chunks (
    id bigint primary key,
    article_url text not null references articles(url) on update cascade on delete cascade,
    chunk_index integer not null,
    content text not null,
    token_estimate integer not null default 0,
    created_at timestamptz not null,
    unique(article_url, chunk_index)
);

create table if not exists crawl_jobs (
    id bigint primary key,
    query text not null,
    platforms jsonb not null default '[]'::jsonb,
    core_terms jsonb not null default '[]'::jsonb,
    start_date text default '',
    end_date text default '',
    status text default 'pending',
    result_count integer not null default 0,
    created_at timestamptz not null,
    updated_at timestamptz not null
);

create table if not exists report_runs (
    id bigint primary key,
    report_type text not null,
    report_date text default '',
    title text not null,
    payload_json jsonb not null,
    ai_status text default 'not_used',
    model text default '',
    created_at timestamptz not null
);

create table if not exists source_tags (
    source_id text not null references sources(id) on update cascade on delete cascade,
    tag text not null,
    primary key(source_id, tag)
);

create table if not exists article_entities (
    id bigserial primary key,
    article_url text not null references articles(url) on update cascade on delete cascade,
    entity_type text not null,
    value text not null,
    source text not null default 'sync',
    confidence numeric not null default 1,
    created_at timestamptz not null default now(),
    unique(article_url, entity_type, value, source)
);

alter table articles add column if not exists tags jsonb not null default '[]'::jsonb;

create index if not exists articles_source_idx on articles(source_id);
create index if not exists articles_platform_idx on articles(platform);
create index if not exists articles_published_idx on articles(published_at desc nulls last);
create index if not exists articles_last_seen_idx on articles(last_seen_at desc);
create index if not exists articles_risk_sentiment_idx on articles(risk_level, sentiment);
create index if not exists articles_heat_idx on articles(heat_score desc);
create index if not exists articles_tags_gin_idx on articles using gin(tags);
create index if not exists articles_title_trgm_idx on articles using gin(title gin_trgm_ops);
create index if not exists articles_summary_trgm_idx on articles using gin(summary gin_trgm_ops);
create index if not exists articles_keywords_gin_idx on articles using gin(matched_keywords);
create index if not exists articles_core_terms_gin_idx on articles using gin(matched_core_terms);
create index if not exists metrics_article_collected_idx on metrics(article_url, collected_at desc);
create unique index if not exists metrics_article_collected_unique on metrics(article_url, collected_at);
create index if not exists metrics_platform_collected_idx on metrics(platform, collected_at desc);
create index if not exists comments_article_idx on comments(article_url);
create index if not exists chunks_article_idx on content_chunks(article_url, chunk_index);
create index if not exists report_runs_created_idx on report_runs(created_at desc);
create index if not exists article_entities_lookup_idx on article_entities(entity_type, value);

alter table sources enable row level security;
alter table articles enable row level security;
alter table metrics enable row level security;
alter table comments enable row level security;
alter table content_chunks enable row level security;
alter table crawl_jobs enable row level security;
alter table report_runs enable row level security;
alter table source_tags enable row level security;
alter table article_entities enable row level security;

"""


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def as_json(value: Any, default: Any) -> Any:
    if value in (None, ""):
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default


def none_if_empty(value: Any) -> Any:
    if value in ("", None):
        return None
    text = str(value).strip()
    return None if text.lower() in {"invalid date", "none", "null"} else value


def stable_id(*parts: Any) -> int:
    text = "\x1f".join(str(part or "") for part in parts)
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF


def rows(sqlite_conn: sqlite3.Connection, table: str) -> list[sqlite3.Row]:
    return sqlite_conn.execute(f"select * from {table}").fetchall()


def source_maps(source_rows: list[sqlite3.Row]) -> tuple[dict[str, str], dict[str, list[str]]]:
    names = {r["id"]: r["name"] for r in source_rows}
    tags = {r["id"]: [str(tag) for tag in as_json(r["tags"], [])] for r in source_rows}
    return names, tags


def upsert_values(pg_conn, table: str, columns: list[str], values: list[tuple], conflict: str, update: str) -> int:
    if not values:
        return 0
    sql = f"""
        insert into {table} ({", ".join(columns)})
        values %s
        on conflict {conflict} do update set {update}
    """
    with pg_conn.cursor() as cur:
        execute_values(cur, sql, values, page_size=500)
    return len(values)


def sync(sqlite_path: Path, env_path: Path, dry_run: bool = False) -> dict[str, int]:
    env = load_env(env_path)
    db_url = env.get("SUPABASE_DB_URL")
    if not db_url:
        raise RuntimeError("SUPABASE_DB_URL is missing")

    sqlite_conn = sqlite3.connect(sqlite_path)
    sqlite_conn.row_factory = sqlite3.Row
    pg_conn = psycopg2.connect(db_url)

    counts: dict[str, int] = {}
    try:
        with pg_conn:
            with pg_conn.cursor() as cur:
                cur.execute(SCHEMA_SQL)

            source_rows = rows(sqlite_conn, "sources")
            source_names, source_tags = source_maps(source_rows)
            source_values = [
                (
                    r["id"],
                    r["name"],
                    r["type"],
                    r["platform"],
                    r["url"],
                    Json(as_json(r["tags"], [])),
                    bool(r["enabled"]),
                    r["updated_at"],
                )
                for r in source_rows
            ]
            counts["sources"] = upsert_values(
                pg_conn,
                "sources",
                ["id", "name", "type", "platform", "url", "tags", "enabled", "updated_at"],
                source_values,
                "(id)",
                "name=excluded.name,type=excluded.type,platform=excluded.platform,url=excluded.url,"
                "tags=excluded.tags,enabled=excluded.enabled,updated_at=excluded.updated_at",
            )

            article_values = [
                (
                    stable_id(r["url"]),
                    r["source_id"],
                    source_names.get(r["source_id"], r["platform"] or r["source_id"]),
                    r["title"],
                    r["url"],
                    r["summary"] or r["title"],
                    r["author"] or source_names.get(r["source_id"], ""),
                    none_if_empty(r["published_at"]),
                    r["content_status"],
                    r["sentiment"],
                    r["risk_level"],
                    r["heat_score"],
                    Json(source_tags.get(r["source_id"], [])),
                    Json(as_json(r["matched_keywords"], [])),
                    Json(as_json(r["matched_core_terms"], [])),
                    Json(as_json(r["raw_json"], {})),
                    r["first_seen_at"],
                    r["last_seen_at"],
                )
                for r in rows(sqlite_conn, "articles")
            ]
            counts["articles"] = upsert_values(
                pg_conn,
                "articles",
                [
                    "id",
                    "source_id",
                    "platform",
                    "title",
                    "url",
                    "summary",
                    "author",
                    "published_at",
                    "content_status",
                    "sentiment",
                    "risk_level",
                    "heat_score",
                    "tags",
                    "matched_keywords",
                    "matched_core_terms",
                    "raw_json",
                    "first_seen_at",
                    "last_seen_at",
                ],
                article_values,
                "(url)",
                "id=excluded.id,source_id=excluded.source_id,platform=excluded.platform,"
                "title=excluded.title,summary=excluded.summary,author=excluded.author,"
                "published_at=excluded.published_at,content_status=excluded.content_status,"
                "sentiment=excluded.sentiment,risk_level=excluded.risk_level,heat_score=excluded.heat_score,"
                "tags=excluded.tags,"
                "matched_keywords=excluded.matched_keywords,matched_core_terms=excluded.matched_core_terms,"
                "raw_json=excluded.raw_json,first_seen_at=excluded.first_seen_at,last_seen_at=excluded.last_seen_at",
            )

            with pg_conn.cursor() as cur:
                cur.execute("select url from articles")
                pg_article_urls = {row[0] for row in cur.fetchall()}
            article_platforms = {
                r["url"]: source_names.get(r["source_id"], r["platform"] or r["source_id"])
                for r in rows(sqlite_conn, "articles")
                if r["url"] in pg_article_urls
            }
            metric_values = [
                (
                    stable_id(r["article_url"], r["collected_at"]),
                    r["article_url"],
                    article_platforms.get(r["article_url"], r["platform"]),
                    r["read_count"],
                    r["like_count"],
                    r["comment_count"],
                    r["share_count"],
                    r["heat_score"],
                    r["collected_at"],
                )
                for r in rows(sqlite_conn, "metrics")
                if r["article_url"] in article_platforms
            ]
            counts["metrics"] = upsert_values(
                pg_conn,
                "metrics",
                [
                    "id",
                    "article_url",
                    "platform",
                    "read_count",
                    "like_count",
                    "comment_count",
                    "share_count",
                    "heat_score",
                    "collected_at",
                ],
                metric_values,
                "(article_url, collected_at)",
                "article_url=excluded.article_url,platform=excluded.platform,read_count=excluded.read_count,"
                "like_count=excluded.like_count,comment_count=excluded.comment_count,"
                "share_count=excluded.share_count,heat_score=excluded.heat_score,collected_at=excluded.collected_at",
            )

            table_specs = [
                (
                    "comments",
                    ["id", "article_url", "platform", "author", "content", "published_at", "like_count", "sentiment", "raw_json", "created_at"],
                    lambda r: (
                        stable_id(r["article_url"], r["author"], r["content"], r["published_at"]),
                        r["article_url"],
                        article_platforms.get(r["article_url"], r["platform"]),
                        r["author"],
                        r["content"],
                        none_if_empty(r["published_at"]),
                        r["like_count"],
                        r["sentiment"],
                        Json(as_json(r["raw_json"], {})),
                        r["created_at"],
                    ),
                ),
                (
                    "content_chunks",
                    ["id", "article_url", "chunk_index", "content", "token_estimate", "created_at"],
                    lambda r: (stable_id(r["article_url"], r["chunk_index"]), r["article_url"], r["chunk_index"], r["content"], r["token_estimate"], r["created_at"]),
                ),
                (
                    "crawl_jobs",
                    ["id", "query", "platforms", "core_terms", "start_date", "end_date", "status", "result_count", "created_at", "updated_at"],
                    lambda r: (
                        stable_id(r["query"], r["created_at"]),
                        r["query"],
                        Json(as_json(r["platforms"], [])),
                        Json(as_json(r["core_terms"], [])),
                        r["start_date"],
                        r["end_date"],
                        r["status"],
                        r["result_count"],
                        r["created_at"],
                        r["updated_at"],
                    ),
                ),
                (
                    "report_runs",
                    ["id", "report_type", "report_date", "title", "payload_json", "ai_status", "model", "created_at"],
                    lambda r: (
                        stable_id(r["report_type"], r["report_date"], r["title"], r["created_at"]),
                        r["report_type"],
                        r["report_date"],
                        r["title"],
                        Json(as_json(r["payload_json"], {})),
                        r["ai_status"],
                        r["model"],
                        r["created_at"],
                    ),
                ),
            ]
            for table, columns, mapper in table_specs:
                values = [
                    mapper(r)
                    for r in rows(sqlite_conn, table)
                    if "article_url" not in r.keys() or r["article_url"] in article_platforms
                ]
                counts[table] = upsert_values(
                    pg_conn,
                    table,
                    columns,
                    values,
                    "(id)",
                    ",".join(f"{c}=excluded.{c}" for c in columns if c != "id"),
                )

            with pg_conn.cursor() as cur:
                cur.execute("truncate source_tags")
                source_tag_values = []
                for r in rows(sqlite_conn, "sources"):
                    for tag in as_json(r["tags"], []):
                        source_tag_values.append((r["id"], str(tag)))
                if source_tag_values:
                    execute_values(
                        cur,
                        """
                        insert into source_tags (source_id, tag)
                        values %s
                        on conflict (source_id, tag) do nothing
                        """,
                        source_tag_values,
                    )
                counts["source_tags"] = len(source_tag_values)

                cur.execute("delete from article_entities where source='sync'")
                entity_values = []
                for r in rows(sqlite_conn, "articles"):
                    for item in as_json(r["matched_keywords"], []):
                        entity_values.append((r["url"], "keyword", str(item), "sync", 1))
                    for item in as_json(r["matched_core_terms"], []):
                        entity_values.append((r["url"], "core_term", str(item), "sync", 1))
                if entity_values:
                    execute_values(
                        cur,
                        """
                        insert into article_entities (article_url, entity_type, value, source, confidence)
                        values %s
                        on conflict (article_url, entity_type, value, source) do update set
                            confidence=excluded.confidence
                        """,
                        entity_values,
                    )
                counts["article_entities"] = len(entity_values)

            if dry_run:
                pg_conn.rollback()
            else:
                pg_conn.commit()
    finally:
        sqlite_conn.close()
        pg_conn.close()

    return counts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sqlite", type=Path, default=DEFAULT_SQLITE)
    parser.add_argument("--env", type=Path, default=DEFAULT_ENV)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    counts = sync(args.sqlite, args.env, args.dry_run)
    for name in sorted(counts):
        print(f"{name}={counts[name]}")


if __name__ == "__main__":
    main()
