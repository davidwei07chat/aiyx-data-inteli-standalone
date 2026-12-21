from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class FrequencyGroup:
    name: str
    tags: list[str] = field(default_factory=list)
    required_patterns: list[re.Pattern[str]] = field(default_factory=list)
    include_patterns: list[re.Pattern[str]] = field(default_factory=list)
    exclude_patterns: list[re.Pattern[str]] = field(default_factory=list)


@dataclass(frozen=True)
class FrequencyMatch:
    groups: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class FrequencyRules:
    global_filters: list[re.Pattern[str]] = field(default_factory=list)
    groups: list[FrequencyGroup] = field(default_factory=list)

    def match(self, text: str) -> FrequencyMatch:
        if any(pattern.search(text) for pattern in self.global_filters):
            return FrequencyMatch()
        matched_groups: list[str] = []
        matched_tags: list[str] = []
        for group in self.groups:
            if any(not pattern.search(text) for pattern in group.required_patterns):
                continue
            if group.include_patterns and not any(pattern.search(text) for pattern in group.include_patterns):
                continue
            if any(pattern.search(text) for pattern in group.exclude_patterns):
                continue
            matched_groups.append(group.name)
            matched_tags.extend(group.tags)
        return FrequencyMatch(groups=matched_groups, tags=list(dict.fromkeys(matched_tags)))


def load_frequency_rules(path: str | Path) -> FrequencyRules:
    frequency_path = Path(path)
    if not frequency_path.exists():
        return FrequencyRules()
    return parse_frequency_rules(frequency_path.read_text(encoding="utf-8"))


def parse_frequency_rules(text: str) -> FrequencyRules:
    global_filters: list[re.Pattern[str]] = []
    groups: list[FrequencyGroup] = []
    section = ""
    current_name = ""
    current_tags: list[str] = []
    required: list[re.Pattern[str]] = []
    included: list[re.Pattern[str]] = []
    excluded: list[re.Pattern[str]] = []

    def finish_group() -> None:
        nonlocal current_name, current_tags, required, included, excluded
        if current_name:
            groups.append(FrequencyGroup(current_name, current_tags, required, included, excluded))
        current_name, current_tags = "", []
        required, included, excluded = [], [], []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        header = re.fullmatch(r"\[([^\]]+)\]", line)
        if header:
            finish_group()
            section = header.group(1)
            if section not in {"GLOBAL_FILTER", "WORD_GROUPS"}:
                current_name = section
            continue
        if section == "GLOBAL_FILTER":
            pattern = compile_rule_pattern(line)
            if pattern:
                global_filters.append(pattern)
            continue
        if not current_name:
            continue
        if line.startswith("@tags:"):
            current_tags = list(dict.fromkeys(filter(None, re.split(r"[，,\s]+", line[6:].strip()))))
            continue
        target = included
        if line.startswith("+"):
            target, line = required, line[1:].strip()
        elif line.startswith("!"):
            target, line = excluded, line[1:].strip()
        pattern = compile_rule_pattern(line)
        if pattern:
            target.append(pattern)
    finish_group()
    return FrequencyRules(global_filters=global_filters, groups=groups)


def compile_rule_pattern(value: str) -> re.Pattern[str] | None:
    expression = value.strip()
    if len(expression) >= 2 and expression.startswith("/") and expression.endswith("/"):
        expression = expression[1:-1]
    if not expression:
        return None
    try:
        return re.compile(expression, re.IGNORECASE)
    except re.error as exc:
        raise ValueError(f"Invalid frequency rule pattern: {value}") from exc
