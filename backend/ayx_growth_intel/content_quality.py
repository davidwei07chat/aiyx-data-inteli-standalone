from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from html import unescape


METRIC_ONLY_RE = re.compile(r"^[\d.,]+\s*(?:万|亿|千|百|k|K|w|W)?$")
METADATA_PREFIXES = ("互动数据", "热度:", "热度：", "创建时间", "热榜排名")
METRIC_MULTIPLIERS = {
    "百": 100,
    "千": 1_000,
    "k": 1_000,
    "K": 1_000,
    "w": 10_000,
    "W": 10_000,
    "万": 10_000,
    "亿": 100_000_000,
}


def clean_plain_text(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    text = unescape(text)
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
