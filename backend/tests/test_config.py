from ayx_growth_intel.config import load_config, normalize_source_tags
from ayx_growth_intel.config import SourceConfig
import pytest
import requests

from ayx_growth_intel.collectors.hotlist_collector import HotlistCollector, batch_from_items
from ayx_growth_intel.collectors.rss_collector import explicit_created_time, hacker_news_metric, rss_source_metric
from ayx_growth_intel.models import Article, CollectionBatch
from ayx_growth_intel.storage import Repository


def test_web_intel_endpoint_can_be_overridden_by_environment(monkeypatch) -> None:
    monkeypatch.setenv("AYX_WEB_INTEL_ENDPOINT", "http://crawler:11235")

    config = load_config("config/sources.yaml")

    assert config.web_intel_endpoint == "http://crawler:11235"


def test_source_tags_are_normalized_from_the_source_configuration() -> None:
    tags = normalize_source_tags({"type": "rss", "tags": ["餐饮美食餐饮", "餐饮美食", "餐饮"]})

    assert tags == ["RSS源", "餐饮"]


def test_supabase_sync_is_disabled_without_env(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_BACKEND", raising=False)
    monkeypatch.delenv("SUPABASE_DB_URL", raising=False)

    repo = Repository(tmp_path / "test.db")

    assert repo.sync_supabase_snapshot() == {"enabled": False}


def test_hotlist_article_platform_uses_source_name() -> None:
    source = SourceConfig(id="hongcan", name="红餐网", type="hotlist", platform="财经")

    batch = batch_from_items(source, [{"title": "x", "url": "https://example.com/x", "views": 42}])

    assert batch.articles[0].platform == "红餐网"
    assert batch.articles[0].author == ""
    assert batch.metrics[0].platform == "红餐网"
    assert batch.metrics[0].values == {"阅读": 42}


def test_hotlist_does_not_invent_engagement_metrics() -> None:
    source = SourceConfig(id="example", name="示例热榜", type="hotlist", platform="热榜")

    batch = batch_from_items(source, [{"title": "x", "url": "https://example.com/x"}])

    assert batch.metrics == []


def test_hacker_news_metadata_is_extracted_as_source_metrics() -> None:
    source = SourceConfig(id="hacker-news", name="Hacker News", type="rss", platform="科技")
    entry = {"summary": "Article URL: https://example.com Comments URL: https://news.ycombinator.com/item?id=1 Points: 41 # Comments: 29"}

    metric = hacker_news_metric(source, entry, "https://example.com", "Hacker News")

    assert metric is not None
    assert metric.values == {"积分": 41, "评论": 29}
    assert metric.comment_count == 29


def test_rss_metrics_only_use_explicitly_labelled_source_values() -> None:
    entry = {
        "summary": "\u4ea4\u4e92\u6570\u636e \u9605\u8bfb\u6570\uff1a1,234 \u70b9\u8d5e\u6570\uff1a7 \u6536\u85cf\u6570\uff1a2 \u8f6c\u53d1\u6570\uff1a3 \u8bc4\u8bba\u6570\uff1a4 \u70ed\u5ea6\uff1a9 \u6b63\u6587\u8bf4\u70ed\u5ea6\u9ad8\u4e0d\u662f\u6307\u6807",
    }

    metric = rss_source_metric("https://example.com/article", "RSS", entry)

    assert metric is not None
    assert metric.values == {"\u9605\u8bfb": 1234, "\u70b9\u8d5e": 7, "\u6536\u85cf": 2, "\u8f6c\u53d1": 3, "\u8bc4\u8bba": 4, "\u70ed\u5ea6": 9}
    assert metric.read_count == 1234
    assert metric.like_count == 7
    assert metric.share_count == 3
    assert metric.comment_count == 4


def test_rss_metrics_do_not_invent_values_without_a_label() -> None:
    metric = rss_source_metric("https://example.com/article", "RSS", {"summary": "\u6b63\u6587\u63d0\u5230 1,234 \u6b21\u6d4f\u89c8\u548c\u70ed\u5ea6\u9ad8"})

    assert metric is None


def test_rss_uses_only_explicit_source_created_time_when_standard_date_is_missing() -> None:
    assert explicit_created_time({"summary": "\u4ea4\u4e92\u6570\u636e \u521b\u5efa\u65f6\u95f4\uff1a2026-08-12 10:06:14"}) == "2026-08-12 10:06:14"
    assert explicit_created_time({"summary": "\u6b63\u6587\u63d0\u5230 2026-08-12 10:06:14"}) == ""


def test_hotlist_does_not_fall_back_to_historical_archive(monkeypatch) -> None:
    source = SourceConfig(id="example", name="\u793a\u4f8b\u70ed\u699c", type="hotlist", platform="\u70ed\u699c")
    monkeypatch.setattr("ayx_growth_intel.collectors.hotlist_collector.requests.get", lambda *args, **kwargs: (_ for _ in ()).throw(requests.RequestException("blocked")))

    with pytest.raises(requests.RequestException, match="Current hotlist unavailable"):
        HotlistCollector().collect(source)


def test_latest_articles_searches_source_name(tmp_path) -> None:
    repo = Repository(tmp_path / "test.db")
    repo.upsert_source("hongcan", "红餐网", "rss", "RSS", "https://example.com/rss", ["餐饮美食"])
    repo.save_batch(CollectionBatch(articles=[
        Article(source_id="hongcan", platform="RSS", title="供应链观察", url="https://example.com/a")
    ]))

    rows = repo.latest_articles(limit=200, days=30, query="红餐")

    assert [row["source_id"] for row in rows] == ["hongcan"]


def test_collection_job_records_start_and_finish_time(tmp_path) -> None:
    repo = Repository(tmp_path / "test.db")
    job_id = repo.create_job({"query": "auto_collect", "status": "running"})

    repo.finish_job(job_id, "completed", 12)
    job = repo.latest_jobs(1)[0]

    assert job["query"] == "auto_collect"
    assert job["status"] == "completed"
    assert job["result_count"] == 12
    assert job["created_at"] <= job["updated_at"]


def test_running_collection_jobs_are_marked_interrupted_on_restart(tmp_path) -> None:
    db_path = tmp_path / "test.db"
    repo = Repository(db_path)
    repo.create_job({"query": "auto_collect", "status": "running"})

    restarted = Repository(db_path)
    job = restarted.latest_jobs(1)[0]

    assert job["status"] == "interrupted"
