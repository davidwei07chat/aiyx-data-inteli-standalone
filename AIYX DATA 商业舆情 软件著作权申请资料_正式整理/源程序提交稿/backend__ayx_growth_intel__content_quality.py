from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from html import unescape


METRIC_ONLY_RE = re.compile(r"^[\d.,]+\s*(?:\u4e07|\u4ebf|\u5343|\u767e|k|K|w|W)?$")
METADATA_PREFIXES = (
    "\u4e92\u52a8\u6570\u636e",
    "\u70ed\u5ea6:",
    "\u70ed\u5ea6\uff1a",
    "\u521b\u5efa\u65f6\u95f4",
    "\u70ed\u699c\u6392\u540d",
)
BLOCKED_CONTENT_MARKERS = (
    "\u62fc\u56fe\u5757",
    "\u62d6\u52a8\u84dd\u8272",
    "\u9a8c\u8bc1\u8d85\u65f6",
    "\u9a8c\u8bc1\u6210\u529f",
    "\u63d0\u4ea4\u9a8c\u8bc1",
)
ICON_METADATA_RE = re.compile(
    r"^\s*\{\s*['\"]icon['\"]\s*:\s*\{.*?['\"]url['\"]\s*:\s*['\"]https?://",
    re.IGNORECASE | re.DOTALL,
)
SITE_CHROME_PATTERNS = (
    re.compile(
        r"关于我们\s*网站声明\s*联系方式\s*用户反馈\s*网站地图\s*帮助\s*首页\s*电报\s*话题\s*盯盘\s*VIP\s*FM\s*投研\s*下载",
        re.IGNORECASE,
    ),
)
METRIC_MULTIPLIERS = {
    "\u767e": 100,
    "\u5343": 1_000,
    "k": 1_000,
    "K": 1_000,
    "w": 10_000,
    "W": 10_000,
    "\u4e07": 10_000,
    "\u4ebf": 100_000_000,
}


def clean_plain_text(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    text = unescape(text)
    for pattern in SITE_CHROME_PATTERNS:
        text = pattern.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_article_summary(title: str, summary: str) -> str:
    text = clean_plain_text(summary)
    if is_usable_summary(title, text):
        return text[:360]
    return ""


def is_usable_summary(title: str, summary: str) -> bool:
    text = clean_plain_text(summary)
    if not text:
        return False
    if METRIC_ONLY_RE.fullmatch(text):
        return False
    if any(text.startswith(prefix) for prefix in METADATA_PREFIXES):
        return False
    if any(marker in text for marker in BLOCKED_CONTENT_MARKERS):
        return False
    if ICON_METADATA_RE.match(text):
        return False
    if text == clean_plain_text(title):
        return False
    return True


def parse_metric_count(value: str) -> int:
    text = clean_plain_text(value).replace(",", "")
    if not METRIC_ONLY_RE.fullmatch(text):
        return 0
    unit = text[-1] if text and text[-1] in METRIC_MULTIPLIERS else ""
    number = text[:-1].strip() if unit else text
    try:
        return int(Decimal(number) * METRIC_MULTIPLIERS.get(unit, 1))
    except (InvalidOperation, ValueError):
        return 0
