from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import requests
from pydantic import BaseModel, Field

from ayx_growth_intel.config import AppConfig


class ReportEvent(BaseModel):
    title: str = Field(description="Event title")
    source: str = Field(description="Source platform or channel")
    url: str = Field(description="Original evidence URL")
    summary: str = Field(description="Concise evidence-backed event summary")
    risk_level: str = Field(description="Event risk level")
    sentiment: str = Field(description="Event sentiment")
    heat_score: float = Field(description="Heat score computed by the system")
    read_count: int = Field(description="Latest read count")
    comment_count: int = Field(description="Latest comment count")
    share_count: int = Field(description="Latest share count")
    matched_core_terms: list[str] = Field(description="Matched risk or strategic terms")


class IndustryReportSection(BaseModel):
    industry: str = Field(description="Industry name")
    event_count: int = Field(description="Number of matched events")
    high_risk_count: int = Field(description="Number of high or critical risk events")
    negative_count: int = Field(description="Number of negative events")
    heat_index: float = Field(description="Aggregated heat index")
    summary: str = Field(description="Executive industry summary in Chinese")
    top_events: list[ReportEvent] = Field(description="Top evidence-backed events")
    recommendations: list[str] = Field(description="Actionable recommendations for business users")


class GrowthIntelReport(BaseModel):
    core_trends: str = Field(description="Competitor intelligence and growth opportunities in Chinese")
    sentiment_controversy: str = Field(description="Consumer attitudes, purchase barriers, and controversies in Chinese")
    signals: str = Field(description="Sentiment development and risk signals in Chinese")
    rss_insights: str = Field(description="Professional-source and industry increment insights in Chinese")
    pros_cons: str = Field(description="Opportunities, risks, constraints, and misjudgment costs in Chinese")
    growth_recommendations: str = Field(description="Concrete growth recommendations in Chinese")
    outlook_strategy: str = Field(description="Backward-compatible decision summary in Chinese")
    standalone_summaries: list[str] = Field(default_factory=list, description="Standalone source summaries")


class AIReportGenerator:
    def __init__(self, config: AppConfig, analysis_prompt_path: str | Path | None = None):
        self.config = config
        self.analysis_prompt_path = Path(analysis_prompt_path) if analysis_prompt_path else None

    def generate(self, base_report: dict[str, Any]) -> dict[str, Any]:
        if not self.config.ai_report_enabled or not self.config.ai_report_api_key:
            return self._with_status(base_report, "disabled")

        try:
            return self._call_model(base_report)
        except Exception as exc:
            fallback = self._with_status(base_report, "failed")
            fallback["ai_error"] = str(exc)
            return fallback

    def _call_model(self, base_report: dict[str, Any]) -> dict[str, Any]:
        schema = make_strict_json_schema(GrowthIntelReport.model_json_schema())
        payload = {
            "model": self.config.ai_report_model,
            "messages": [
                {"role": "system", "content": self._analysis_prompt()},
                {"role": "user", "content": json.dumps(compact_report_for_model(base_report), ensure_ascii=False)},
            ],
            "temperature": 0.2,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "ayx_growth_intel_report",
                    "strict": True,
                    "schema": schema,
                },
            },
        }
        response = self._post_chat(payload)
        if response.status_code in {400, 422}:
            payload.pop("response_format", None)
            payload["messages"][0]["content"] += "\n\n只输出有效 JSON，字段必须符合报告结构，不要输出 Markdown。"
            response = self._post_chat(payload)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        parsed = GrowthIntelReport.model_validate(json.loads(clean_json_content(content))).model_dump()
        parsed.update({
            "title": base_report.get("title", "大消费数据洞察分析"),
            "report_date": base_report.get("report_date", "latest"),
            "executive_summary": parsed["outlook_strategy"],
            "total_events": base_report.get("total_events", 0),
            "high_risk": base_report.get("high_risk", 0),
            "negative": base_report.get("negative", 0),
            "industries": base_report.get("industries", []),
            "ai_status": "generated",
            "model": self.config.ai_report_model,
            "analysis_method": "configured_prompt_model",
            "analysis_prompt": self.analysis_prompt_path.name if self.analysis_prompt_path else "built_in_prompt",
            "analysis_dimensions": ["市场情绪与争议", "热点与风险信号", "增长趋势与机会"],
        })
        return parsed

    def _post_chat(self, payload: dict[str, Any]) -> requests.Response:
        return requests.post(
            f"{self.config.ai_report_api_base.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.config.ai_report_api_key}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=self.config.ai_report_timeout,
        )

    def _analysis_prompt(self) -> str:
        if self.analysis_prompt_path and self.analysis_prompt_path.exists():
            return self.analysis_prompt_path.read_text(encoding="utf-8").strip()
        return (
            "你是企业级大消费增长情报分析师。基于输入证据生成结构化中文报告，"
            "所有判断必须来自输入数据，不得编造事实，只输出符合 JSON Schema 的 JSON。"
        )

    def _with_status(self, base_report: dict[str, Any], status: str) -> dict[str, Any]:
        enriched = dict(base_report)
        enriched.update({
            "ai_status": status,
            "model": self.config.ai_report_model if status != "disabled" else "",
            "core_trends": "暂无 AI 竞品战情与增长机会分析。",
            "sentiment_controversy": "暂无 AI 消费者态度与购买阻力分析。",
            "signals": "暂无 AI 舆情发展与风险信号分析。",
            "rss_insights": "暂无 AI 专业来源与产业增量分析。",
            "pros_cons": "暂无 AI 利弊分析。",
            "growth_recommendations": "暂无 AI 增长建议。",
            "outlook_strategy": base_report.get("executive_summary", "暂无报告摘要。"),
            "standalone_summaries": [],
            "analysis_method": "rules_only",
            "analysis_prompt": "",
            "analysis_dimensions": ["基础事件统计"],
        })
        return enriched


def make_strict_json_schema(schema: dict[str, Any]) -> dict[str, Any]:
    strict_schema = json.loads(json.dumps(schema))
    _mark_objects_strict(strict_schema)
    return strict_schema


def clean_json_content(content: str) -> str:
    value = content.strip()
    if value.startswith("```"):
        value = value.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return value


def compact_report_for_model(report: dict[str, Any]) -> dict[str, Any]:
    compact = dict(report)
    compact["industries"] = []
    event_catalog: dict[str, dict[str, Any]] = {}
    for section in report.get("industries", []):
        next_section = dict(section)
        next_section["summary"] = truncate_text(str(next_section.get("summary", "")), 240)
        top_events = next_section.get("top_events", [])[:4]
        for event in top_events:
            event_key = str(event.get("url") or event.get("title") or "")
            if not event_key:
                continue
            existing = event_catalog.setdefault(
                event_key,
                {
                    **event,
                    "title": truncate_text(str(event.get("title", "")), 160),
                    "summary": truncate_text(str(event.get("summary", "")), 420),
                    "industries": [],
                },
            )
            if section.get("industry") and section.get("industry") not in existing["industries"]:
                existing["industries"].append(section["industry"])
        next_section["top_events"] = [
            {
                "title": truncate_text(str(event.get("title", "")), 160),
                "source": event.get("source", ""),
                "url": event.get("url", ""),
                "risk_level": event.get("risk_level", ""),
                "sentiment": event.get("sentiment", ""),
                "heat_score": event.get("heat_score", 0),
            }
            for event in top_events
        ]
        compact["industries"].append(next_section)
    compact["event_catalog"] = sorted(
        event_catalog.values(),
        key=lambda event: (float(event.get("heat_score") or 0), len(event.get("industries", []))),
        reverse=True,
    )[:30]
    compact["source_wide_overview"] = {
        "distinct_event_count": len(event_catalog),
        "top_industries": [
            {
                "industry": section.get("industry", ""),
                "event_count": section.get("event_count", 0),
                "heat_index": section.get("heat_index", 0),
            }
            for section in sorted(
                compact["industries"],
                key=lambda item: (int(item.get("event_count") or 0), float(item.get("heat_index") or 0)),
                reverse=True,
            )[:8]
        ],
        "platforms": sorted({
            str(event.get("source", ""))
            for event in event_catalog.values()
            if event.get("source")
        }),
    }
    compact["analysis_requirements"] = [
        "报告定位是采集数据源全局巡检和归纳分析，不是单品牌个案报告。",
        "仅分析最近 2 天输入证据，重点输出变化分析、提升分析、新热点分析、风险变化和可执行增长建议。",
        "outlook_strategy 和 executive summary 的第一句必须先概括整体数据结构、主要行业覆盖和多主题格局，不要以任何具体品牌或单一事件开头。",
        "除非单一品牌占 distinct_event_count 的半数以上，否则不得让一个品牌或事件主导整份报告。",
        "每个主要字段在数据允许时至少综合 3 个不同主题、品牌、品类或平台。",
        "优先使用 event_catalog 作为去重证据清单；industries 只用于覆盖面和规模判断。",
        "单个品牌可以作为案例出现，但应放在行业或主题段落内，不能替代全局结论。",
    ]
    return compact


def truncate_text(value: str, limit: int) -> str:
    return value if len(value) <= limit else f"{value[:limit]}…"


def _mark_objects_strict(node: Any) -> None:
    if isinstance(node, dict):
        if node.get("type") == "object":
            properties = node.get("properties", {})
            if properties:
                node["additionalProperties"] = False
                node["required"] = list(properties.keys())
        for value in node.values():
            _mark_objects_strict(value)
    elif isinstance(node, list):
        for item in node:
            _mark_objects_strict(item)
