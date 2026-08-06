from __future__ import annotations

from datetime import datetime, timedelta, timezone
from html import unescape
import re
from urllib.parse import urlparse

from dateutil import parser as date_parser
import feedparser
import requests

from ayx_growth_intel.config import SourceConfig
from ayx_growth_intel.content_extractor import best_article_summary, extract_entry_content, fetch_article_content
from ayx_growth_intel.models import Article, CollectionBatch, Metric

from .base import Collector


class RssCollector(Collector):
    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def collect(self, source: SourceConfig) -> CollectionBatch:
        response = requests.get(source.url, timeout=self.timeout, headers={"User-Agent": "AiYX-DATA-INTELI/0.1"})
        response.raise_for_status()
        feed = feedparser.parse(response.content)
        batch = CollectionBatch()
        platform = source.name or source.id
        cutoff = datetime.now(timezone.utc) - timedelta(days=15)
        failed_content_hosts: set[str] = set()
        for entry in feed.entries:
            url = entry.get("link", "")
            published = entry.get("published") or entry.get("updated") or ""
            try:
                published_date = date_parser.parse(published) if published else None
                if published_date and published_date.tzinfo is None:
                    published_date = published_date.replace(tzinfo=timezone.utc)
                if published_date and published_date < cutoff:
                    continue
                published_at = published_date.isoformat() if published_date else ""
            except Exception:
                published_at = published
            raw_summary = clean_summary(entry.get("summary", "") or entry.get("description", ""))
            content = extract_entry_content(entry)
            host = urlparse(url).netloc
            if not content and host and host not in failed_content_hosts:
                content = fetch_article_content(url, timeout=min(self.timeout, 8))
                if not content:
                    failed_content_hosts.add(host)
            summary = best_article_summary(entry.get("title", ""), raw_summary, content)
            author = entry.get("author", "") or source.name
            batch.articles.append(
                Article(
                    source_id=source.id,
                    platform=platform,
                    title=entry.get("title", ""),
                    url=url,
                    summary=summary,
                    content=content,
                    author=author,
                    published_at=published_at,
                    content_status="full" if content else "summary_only",
                    raw=dict(entry),
                )
            )
            batch.metrics.append(Metric(article_url=url, platform=platform))
            if len(batch.articles) >= source.max_items:
                break
        return batch


def clean_summary(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value)
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()
