import yaml
from fastapi.testclient import TestClient

from ayx_growth_intel.analysis.report_generator import GrowthIntelReport, compact_report_for_model, make_strict_json_schema
from ayx_growth_intel.api.main import article_hot_word_heat, build_hot_words, create_app
from ayx_growth_intel.storage import Repository


def test_daily_report_falls_back_without_ai_key(tmp_path, monkeypatch):
    for key in ["AI_BACKEND_API_KEY", "AI_API_KEY"]:
        monkeypatch.delenv(key, raising=False)
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["ai_report"]["api_key"] = ""
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    client = TestClient(create_app(str(test_config)))
    response = client.post(
        "/reports/daily",
        json={
            "keywords": ["品牌"],
            "core_terms": ["投诉", "故障"],
            "industries": [
                {
                    "name": "消费零售",
                    "keywords": ["消费", "品牌"],
                    "core_terms": ["投诉", "差评"],
                }
            ],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["title"] == "大消费数据洞察分析"
    assert payload["ai_status"] == "disabled"
    assert payload["report_id"] > 0
    assert len(payload["industries"]) == 1


def test_model_report_payload_is_compact():
    report = {
        "industries": [
            {
                "summary": "长" * 300,
                "top_events": [{"title": "题" * 200, "summary": "文" * 800} for _ in range(6)],
            }
        ]
    }

    compact = compact_report_for_model(report)

    assert len(compact["industries"][0]["summary"]) <= 241
    assert len(compact["industries"][0]["top_events"]) == 4
    assert len(compact["event_catalog"][0]["summary"]) <= 421


def test_model_report_payload_deduplicates_repeated_events():
    event = {
        "title": "same event",
        "source": "RSS",
        "url": "https://example.com/same",
        "summary": "same event repeated across sections",
        "risk_level": "medium",
        "sentiment": "neutral",
        "heat_score": 15,
    }
    report = {
        "industries": [
            {"industry": "食品饮料", "summary": "", "top_events": [event]},
            {"industry": "消费零售", "summary": "", "top_events": [event]},
        ]
    }

    compact = compact_report_for_model(report)

    assert len(compact["event_catalog"]) == 1
    assert compact["event_catalog"][0]["industries"] == ["食品饮料", "消费零售"]
    assert compact["source_wide_overview"]["distinct_event_count"] == 1
    assert compact["analysis_requirements"]


def test_hot_words_use_heat_and_source_tags():
    rows = [
        {
            "source_id": "rss-a",
            "platform": "RSS",
            "title": "乐事薯片 食品安全 争议",
            "summary": "",
            "heat_score": 10,
            "matched_keywords": '["食品饮料"]',
            "matched_core_terms": '["争议"]',
        },
        {
            "source_id": "hot-a",
            "platform": "微博",
            "title": "乐事薯片 品控",
            "summary": "",
            "heat_score": 30,
            "matched_keywords": "[]",
            "matched_core_terms": "[]",
        },
    ]

    words = build_hot_words(rows, {"rss-a": ["食品饮料"]}, max_words=10)
    by_term = {word["term"]: word for word in words}

    assert by_term["乐事薯片"]["heat"] == 40
    assert by_term["食品饮料"]["sources"] == ["RSS"]


def test_hot_word_heat_uses_raw_summary_fallback():
    assert article_hot_word_heat({"raw_json": '{"summary": "10.0万"}'}) == 100
    assert article_hot_word_heat({"summary": "https://example.com/p/1234567890123"}) == 1


def test_hot_words_endpoint_uses_lightweight_signals(tmp_path, monkeypatch):
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["app"]["database_path"] = str(tmp_path / "test.db")
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")

    monkeypatch.setattr(
        Repository,
        "latest_article_signals",
        lambda self, limit=300, days=15: [
            {
                "source_id": "rss-a",
                "platform": "RSS",
                "title": "乐事薯片 食品安全",
                "summary": "10.0万",
                "heat_score": 0,
                "matched_keywords": '["食品饮料"]',
                "matched_core_terms": "[]",
            }
        ],
    )

    response = TestClient(create_app(str(test_config))).get("/api/hot-words?limit=9999&days=999")

    assert response.status_code == 200
    assert response.json()[0]["heat"] == 100


def test_daily_report_uses_two_day_window(tmp_path, monkeypatch):
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["app"]["database_path"] = str(tmp_path / "test.db")
    config["ai_report"]["api_key"] = ""
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    calls = []

    def latest_articles(self, limit=100, days=15, offset=0, query=""):
        calls.append({"limit": limit, "days": days, "query": query})
        return []

    monkeypatch.setattr(Repository, "latest_articles", latest_articles)

    response = TestClient(create_app(str(test_config))).post("/reports/daily", json={"limit": 350})

    assert response.status_code == 200
    assert calls[0]["limit"] == 350
    assert calls[0]["days"] == 2


def test_growth_intel_report_schema_matches_prompt_contract():
    payload = {
        "core_trends": "竞品战情与增长机会",
        "sentiment_controversy": "消费者态度与购买阻力",
        "signals": "舆情发展与风险信号",
        "rss_insights": "专业来源与产业增量",
        "pros_cons": "利弊分析",
        "growth_recommendations": "增长建议",
        "outlook_strategy": "决策摘要",
        "standalone_summaries": [],
    }
    report = GrowthIntelReport.model_validate(payload)
    schema = make_strict_json_schema(GrowthIntelReport.model_json_schema())

    assert report.core_trends == "竞品战情与增长机会"
    assert set(payload) == set(schema["properties"])
    assert schema["properties"]["standalone_summaries"]["type"] == "array"
