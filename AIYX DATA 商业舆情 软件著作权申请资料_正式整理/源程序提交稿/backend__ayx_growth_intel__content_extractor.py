from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

import requests

from .content_quality import clean_plain_text, is_usable_summary, normalize_article_summary


MAX_CONTENT_CHARS = 12_000
MIN_CONTENT_CHARS = 40
BLOCKED_PAGE_MARKERS = (
    "wappoc_appmsgcaptcha",
    "captcha",
    "\u5f53\u524d\u73af\u5883\u5f02\u5e38",
    "\u5b8c\u6210\u9a8c\u8bc1",
)


class ReadableTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self.skip_depth += 1
        if tag in {"p", "br", "div", "li", "section", "article", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg"} and self.skip_depth:
            self.skip_depth -= 1
        if tag in {"p", "div", "li", "section", "article", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)

    def text(self) -> str:
        return clean_plain_text(" ".join(self.parts))


def best_article_summary(title: str, summary: str, content: str) -> str:
    normalized = normalize_article_summary(title, summary)
    if normalized:
        return normalized
    text = clean_plain_text(content)
    if is_usable_summary(title, text):
        return text[:360]
    return ""


def extract_entry_content(entry: Any) -> str:
    candidates: list[str] = []
    content_items = entry.get("content") or []
    if isinstance(content_items, list):
        for item in content_items:
            if isinstance(item, dict):
                candidates.append(str(item.get("value") or item.get("content") or ""))
    for key in ("summary_detail", "description_detail"):
        detail = entry.get(key) or {}
        if isinstance(detail, dict):
            candidates.append(str(detail.get("value") or ""))
    for key in ("description", "summary"):
        candidates.append(str(entry.get(key) or ""))
    return best_content_text(candidates)


def best_content_text(candidates: list[str]) -> str:
    texts = [clean_plain_text(value) for value in candidates]
    usable = [text for text in texts if is_usable_summary("", text)]
    if not usable:
        return ""
    return max(usable, key=len)[:MAX_CONTENT_CHARS]


def fetch_article_content(url: str, timeout: int = 8) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return ""
    try:
        response = requests.get(
            url,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; AiYX-DATA-INTELI/0.1; +https://localhost)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )
        response.raise_for_status()
    except requests.RequestException:
        return ""
    content_type = response.headers.get("content-type", "").lower()
    if content_type and not any(kind in content_type for kind in ("html", "text", "xml")):
        return ""
    html = decode_response_html(response)
    marker_text = html.lower()
    if any(marker.lower() in marker_text for marker in BLOCKED_PAGE_MARKERS):
        return ""
    return extract_html_content(html)


def decode_response_html(response: requests.Response) -> str:
    """Prefer the detected page encoding when a server declares a legacy fallback."""
    html = response.text
    # Requests falls back to ISO-8859-1 for some pages that omit an explicit
    # charset. That produces the familiar ``å¯¼è¯­`` style mojibake for UTF-8
    # Chinese content, even when the response bytes themselves are correct.
    if response.encoding and response.encoding.lower() != "iso-8859-1":
        return html
    detected = response.apparent_encoding
    if not detected:
        return html
    try:
        return response.content.decode(detected)
    except (LookupError, UnicodeDecodeError):
        return html


def extract_html_content(html: str) -> str:
    region = first_content_region(html)
    parser = ReadableTextParser()
    try:
        parser.feed(region)
    except Exception:
        return ""
    text = parser.text()
    if len(text) < MIN_CONTENT_CHARS:
        return ""
    return text[:MAX_CONTENT_CHARS]


def first_content_region(html: str) -> str:
    for tag in ("article", "main"):
        match = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", html, flags=re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1)
    for marker in ("article-content", "articleContent", "article_body", "article-body", "post-content", "post_content"):
        match = re.search(
            rf"<(?:div|section)\b[^>]*(?:id|class)=[\"'][^\"']*{re.escape(marker)}[^\"']*[\"'][^>]*>(.*?)</(?:div|section)>",
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )
        if match:
            return match.group(1)
    match = re.search(r"<body\b[^>]*>(.*?)</body>", html, flags=re.IGNORECASE | re.DOTALL)
    return match.group(1) if match else html


def content_from_raw(raw: dict[str, Any]) -> str:
    candidates: list[str] = []
    for key in ("content", "text", "body", "description", "summary", "markdown_preview"):
        candidates.append(str(raw.get(key) or ""))
    for key in ("summary_detail", "description_detail"):
        detail = raw.get(key) or {}
        if isinstance(detail, dict):
            candidates.append(str(detail.get("value") or ""))
    content_items = raw.get("content") or []
    if isinstance(content_items, list):
        for item in content_items:
            if isinstance(item, dict):
                candidates.append(str(item.get("value") or item.get("content") or ""))
    return best_content_text(candidates)
