from __future__ import annotations

import time
from typing import Any
from urllib.parse import urlparse

import requests

from ayx_growth_intel.config import SourceConfig
from ayx_growth_intel.content_extractor import best_article_summary, fetch_article_content
from ayx_growth_intel.models import Article, CollectionBatch, Metric

from .base import Collector


HOTLIST_REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://newsnow.busiyi.world/",
    "Origin": "https://newsnow.busiyi.world",
}


class HotlistCollector(Collector):
    def __init__(self, api_base: str = "https://newsnow.busiyi.world/api/s", timeout: int = 15):
        self.api_base = api_base
        self.timeout = timeout

    def collect(self, source: SourceConfig) -> CollectionBatch:
        response = request_with_retry(
            self.api_base,
            params={"id": source.id, "latest": ""},
            headers=HOTLIST_REQUEST_HEADERS,
            timeout=self.timeout,
        )
        batch = batch_from_items(source, extract_items(response.json()))
        if not batch.articles:
            raise requests.RequestException(f"Current hotlist returned no usable items for {source.id}")
        return batch


def request_with_retry(url: str, **kwargs: Any) -> requests.Response:
    """Retry short-lived transport failures without using historical fallback data."""
    last_error: requests.RequestException | None = None
    for attempt in range(3):
        try:
            response = requests.get(url, **kwargs)
            response.raise_for_status()
            return response
        except requests.RequestException as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.4 * (attempt + 1))
    raise requests.RequestException(f"Current hotlist unavailable: {last_error}") from last_error


def batch_from_items(source: SourceConfig, items: list[dict[str, Any]]) -> CollectionBatch:
    batch = CollectionBatch()
    platform = source.name or source.id
    failed_content_hosts: set[str] = set()
    for index, item in enumerate(items[: source.max_items], start=1):
        title = str(item.get("title") or item.get("name") or "").strip()
        url = str(item.get("url") or item.get("mobileUrl") or "").strip()
        if not title or not url:
            continue
        raw_summary = str(item.get("desc") or item.get("summary") or item.get("extra") or "")
        content = str(item.get("content") or item.get("text") or item.get("description") or "")[:12_000]
        host = urlparse(url).netloc
        if not content and host and host not in failed_content_hosts:
            content = fetch_article_content(url, timeout=8)
            if not content:
                failed_content_hosts.add(host)
        summary = best_article_summary(title, raw_summary, content)
        metric = source_metric(url, platform, item)
        batch.articles.append(
            Article(
                source_id=source.id,
                platform=platform,
                title=title,
                url=url,
                summary=summary,
                author="",
                content=content,
                content_status="full" if content else "summary_only",
                raw={"rank": index, **item},
            )
        )
        if metric:
            batch.metrics.append(metric)
    return batch


def extract_items(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    data = payload.get("data", payload)
    if isinstance(data, dict):
        candidates = data.get("items") or data.get("list") or data.get("data") or []
    else:
        candidates = data
    return [item for item in candidates if isinstance(item, dict)] if isinstance(candidates, list) else []


def parse_heat(value: Any) -> int:
    if value is None:
        return 0
    text = str(value).replace(",", "").strip()
    multiplier = 1
    if text.endswith("万"):
        multiplier = 10000
        text = text[:-1]
    try:
        return int(float(text) * multiplier)
    except ValueError:
        return 0


def source_metric(url: str, platform: str, item: dict[str, Any]) -> Metric | None:
    """Keep only metadata explicitly present in the hotlist response."""
    for key, label in (("views", "阅读"), ("hot", "热度"), ("score", "热度")):
        if key not in item or item[key] in (None, ""):
            continue
        return Metric(article_url=url, platform=platform, values={label: parse_heat(item[key])})
    return None
