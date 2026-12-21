from __future__ import annotations

from datetime import datetime, timedelta, timezone
from html import unescape
import re
import time
from urllib.parse import urlparse

from dateutil import parser as date_parser
import feedparser
import requests

from ayx_growth_intel.config import SourceConfig
from ayx_growth_intel.content_extractor import best_article_summary, extract_entry_content, fetch_article_content
from ayx_growth_intel.content_quality import is_usable_summary
from ayx_growth_intel.models import Article, CollectionBatch, Metric

from .base import Collector


class RssCollector(Collector):
    def __init__(self, timeout: int = 15):
        self.timeout = timeout

    def collect(self, source: SourceConfig) -> CollectionBatch:
        response = rss_request_with_retry(source.url, timeout=self.timeout)
        feed = feedparser.parse(response.content)
        batch = CollectionBatch()
        platform = source.name or source.id
        cutoff = datetime.now(timezone.utc) - timedelta(days=15)
        failed_content_hosts: set[str] = set()
        for entry in feed.entries:
            url = entry.get("link", "")
            title = str(entry.get("title", ""))
            published = entry.get("published") or entry.get("updated") or explicit_created_time(entry)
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
            hn_metric = hacker_news_metric(source, entry, url, platform)
            source_metric = hn_metric or rss_source_metric(url, platform, entry)
            content = extract_entry_content(entry)
            if hn_metric or not is_usable_summary(title, raw_summary):
                content = ""
            host = urlparse(url).netloc
            if not content and host and host not in failed_content_hosts:
                content = fetch_article_content(url, timeout=min(self.timeout, 8))
                if content and not is_usable_summary(title, content):
                    content = ""
                if not content:
                    failed_content_hosts.add(host)
            summary = best_article_summary(title, "" if hn_metric else raw_summary, content)
            if not summary and not content and not is_usable_summary(title, raw_summary):
                continue
            author = entry.get("author", "")
            batch.articles.append(
                Article(
                    source_id=source.id,
                    platform=platform,
                    title=title,
                    url=url,
                    summary=summary,
                    content=content,
                    author=author,
                    published_at=published_at,
                    content_status="full" if content else "summary_only",
                    raw=dict(entry),
                )
            )
            if source_metric:
                batch.metrics.append(source_metric)
            if len(batch.articles) >= source.max_items:
                break
        return batch


def rss_request_with_retry(url: str, timeout: int) -> requests.Response:
    last_error: requests.RequestException | None = None
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=timeout, headers={"User-Agent": "AiYX-DATA-INTELI/0.1"})
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.4 * (attempt + 1))
    raise requests.RequestException(f"RSS source unavailable: {last_error}") from last_error


def clean_summary(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value)
    text = unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def hacker_news_metric(source: SourceConfig, entry, url: str, platform: str) -> Metric | None:
    if source.id != "hacker-news":
        return None
    text = clean_summary(entry.get("summary", "") or entry.get("description", ""))
    points = re.search(r"\bPoints:\s*([\d,]+)", text)
    comments = re.search(r"#\s*Comments:\s*([\d,]+)", text)
    if not points and not comments:
        return None
    values: dict[str, int] = {}
    if points:
        values["\u79ef\u5206"] = int(points.group(1).replace(",", ""))
    if comments:
        values["\u8bc4\u8bba"] = int(comments.group(1).replace(",", ""))
    return Metric(
        article_url=url,
        platform=platform,
        comment_count=values.get("\u8bc4\u8bba", 0),
        values=values,
    )


RSS_METRIC_FIELDS = (
    ("\u9605\u8bfb\u6570", "\u9605\u8bfb", "read_count"),
    ("\u70b9\u8d5e\u6570", "\u70b9\u8d5e", "like_count"),
    ("\u6536\u85cf\u6570", "\u6536\u85cf", None),
    ("\u8f6c\u53d1\u6570", "\u8f6c\u53d1", "share_count"),
    ("\u8bc4\u8bba\u6570", "\u8bc4\u8bba", "comment_count"),
    ("\u70ed\u5ea6", "\u70ed\u5ea6", None),
)
RSS_METRIC_VALUE_RE = re.compile(r"\s*[\uff1a:]\s*([\d][\d,]*(?:\.\d+)?)\s*([\u4e07\u4ebf]|[kKwW])?")
RSS_METRIC_MULTIPLIERS = {"": 1, "k": 1_000, "K": 1_000, "w": 10_000, "W": 10_000, "\u4e07": 10_000, "\u4ebf": 100_000_000}


def rss_source_metric(url: str, platform: str, entry) -> Metric | None:
    """Extract only explicitly labelled metrics from an RSS item."""
    source_text = clean_summary(entry.get("summary", "") or entry.get("description", ""))
    values: dict[str, int] = {}
    counters = {"read_count": 0, "like_count": 0, "comment_count": 0, "share_count": 0}
    for source_label, display_label, counter_name in RSS_METRIC_FIELDS:
        match = re.search(re.escape(source_label) + RSS_METRIC_VALUE_RE.pattern, source_text)
        if not match:
            continue
        number = float(match.group(1).replace(",", ""))
        value = int(number * RSS_METRIC_MULTIPLIERS[match.group(2) or ""])
        values[display_label] = value
        if counter_name:
            counters[counter_name] = value
    if not values:
        return None
    return Metric(article_url=url, platform=platform, values=values, **counters)


def explicit_created_time(entry) -> str:
    """Use a source-declared creation timestamp only when RSS has no standard date."""
    source_text = clean_summary(entry.get("summary", "") or entry.get("description", ""))
    match = re.search(r"\u521b\u5efa\u65f6\u95f4\s*[\uff1a:]\s*(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})", source_text)
    return match.group(1) if match else ""
