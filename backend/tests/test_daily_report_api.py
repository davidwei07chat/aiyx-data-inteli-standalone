from datetime import datetime

import pytest
import yaml

from ayx_growth_intel.analysis.report_generator import GrowthIntelReport, compact_report_for_model, make_strict_json_schema
from ayx_growth_intel.api.main import article_hot_word_heat, build_hot_words, create_app
from ayx_growth_intel.models import Article, CollectionBatch
from ayx_growth_intel.storage import Repository
from auth_test_utils import authenticated_client


@pytest.fixture(autouse=True)
def isolate_auth_database(tmp_path, monkeypatch):
    monkeypatch.setenv("AYX_AUTH_DB_PATH", str(tmp_path / "auth.db"))


def test_daily_report_falls_back_without_ai_key(tmp_path, monkeypatch):
    for key in ["AI_BACKEND_API_KEY", "AI_API_KEY"]:
        monkeypatch.delenv(key, raising=False)
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["ai_report"]["api_key"] = ""
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    client = authenticated_client(create_app(str(test_config)))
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
    assert payload["title"] == "大消费市场情绪分析"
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

    response = authenticated_client(create_app(str(test_config))).get("/api/hot-words?limit=9999&days=999")

    assert response.status_code == 200
    assert response.json()[0]["heat"] == 100


def test_frequency_save_reanalyzes_existing_articles_and_exposes_groups(tmp_path) -> None:
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["app"]["database_path"] = str(tmp_path / "test.db")
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    repo = Repository(tmp_path / "test.db")
    article = Article(
        source_id="pet-news",
        platform="新闻",
        title="麦富迪猫粮推出宠物营养新品",
        url="https://example.com/pet-frequency",
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    client = authenticated_client(create_app(str(test_config)))
    frequency = """
[WORD_GROUPS]
[宠物消费-品牌竞品]
+/宠物|猫粮/
/麦富迪/
@tags:宠物消费
"""

    response = client.post("/api/save", json={"file": "frequency", "content": frequency})

    assert response.status_code == 200
    assert response.json()["reanalyzed"] == 1
    settings = client.get("/settings/runtime").json()
    assert settings["frequency_groups"] == [{"name": "宠物消费-品牌竞品", "tags": ["宠物消费"]}]
    rows = client.get("/articles?days=0").json()
    assert rows[0]["matched_frequency_groups"] == ["宠物消费-品牌竞品"]
    assert rows[0]["matched_frequency_tags"] == ["宠物消费"]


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

    response = authenticated_client(create_app(str(test_config))).post("/reports/daily", json={"limit": 350})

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


def test_event_index_and_status_survive_refresh(tmp_path):
    repo = Repository(tmp_path / "events.db")
    article = Article(
        source_id="news-a",
        platform="新闻",
        author="公开作者",
        title="某餐饮品牌食品安全投诉持续发酵",
        url="https://example.com/event-a",
        summary="消费者集中投诉，品牌正在回应。",
        published_at=datetime.now().astimezone().isoformat(),
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    repo.update_article_analysis(article.url, "negative", "high", 68, ["餐饮"], ["投诉"])

    events = repo.refresh_intelligence_events()
    assert events[0]["stage"] == "预警"
    assert events[0]["recommendations"]
    assert events[0]["lead_url"] == article.url
    assert events[0]["lead_platform"] == article.platform
    assert events[0]["lead_author"] == article.author
    assert events[0]["lead_published_at"] == article.published_at

    assert repo.update_intelligence_event_status(events[0]["id"], "resolved")
    assert repo.refresh_intelligence_events()[0]["status"] == "resolved"


def test_event_does_not_treat_a_source_fallback_as_publisher(tmp_path):
    repo = Repository(tmp_path / "events-no-author.db")
    article = Article(
        source_id="news-a",
        platform="新闻",
        title="某餐饮品牌服务投诉",
        url="https://example.com/event-no-author",
        published_at=datetime.now().astimezone().isoformat(),
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    repo.update_article_analysis(article.url, "negative", "high", 68, ["餐饮"], ["投诉"])

    assert repo.refresh_intelligence_events()[0]["lead_author"] == ""


def test_event_summary_only_counts_events_with_traceable_evidence(tmp_path):
    repo = Repository(tmp_path / "event-summary.db")
    article = Article(
        source_id="news-a",
        platform="新闻",
        title="某品牌收到集中投诉",
        url="https://example.com/event-summary",
        published_at=datetime.now().astimezone().isoformat(),
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    repo.update_article_analysis(article.url, "negative", "high", 68, ["品牌"], ["投诉"])
    repo.refresh_intelligence_events()

    assert repo.intelligence_event_summary() == {"events": 1, "active_events": 1}


def test_event_trend_and_evidence_use_only_source_records(tmp_path):
    repo = Repository(tmp_path / "event-evidence.db")
    article = Article(
        source_id="news-a",
        platform="新闻",
        title="某品牌收到集中投诉",
        url="https://example.com/event-evidence",
        published_at=datetime.now().astimezone().isoformat(),
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    repo.update_article_analysis(article.url, "negative", "high", 68, ["品牌"], ["投诉"])

    event = repo.refresh_intelligence_events()[0]

    assert event["trend"] == "待观察"
    assert [item["url"] for item in repo.event_evidence_articles(event["id"])] == [article.url]


def test_article_filters_can_use_the_full_library(tmp_path):
    repo = Repository(tmp_path / "article-filters.db")
    article = Article(
        source_id="news-a",
        platform="新闻",
        title="某品牌收到集中投诉",
        url="https://example.com/article-filters",
        published_at="2026-01-01T09:30:00+08:00",
    )
    repo.save_batch(CollectionBatch(articles=[article]))
    repo.update_article_analysis(article.url, "negative", "high", 68, ["品牌"], ["投诉"])

    assert [item["url"] for item in repo.latest_articles(days=0, risk_level="high")] == [article.url]
    assert [item["url"] for item in repo.latest_articles(days=0, sentiment="negative")] == [article.url]


