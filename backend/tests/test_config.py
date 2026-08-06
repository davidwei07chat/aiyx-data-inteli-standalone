from ayx_growth_intel.config import load_config
from ayx_growth_intel.config import SourceConfig
from ayx_growth_intel.collectors.hotlist_collector import batch_from_items
from ayx_growth_intel.models import Article, CollectionBatch
from ayx_growth_intel.storage import Repository


def test_web_intel_endpoint_can_be_overridden_by_environment(monkeypatch) -> None:
    monkeypatch.setenv("AYX_WEB_INTEL_ENDPOINT", "http://crawler:11235")

    config = load_config("config/sources.yaml")

    assert config.web_intel_endpoint == "http://crawler:11235"


def test_supabase_sync_is_disabled_without_env(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_BACKEND", raising=False)
    monkeypatch.delenv("SUPABASE_DB_URL", raising=False)

    repo = Repository(tmp_path / "test.db")

    assert repo.sync_supabase_snapshot() == {"enabled": False}


def test_hotlist_article_platform_uses_source_name() -> None:
    source = SourceConfig(id="hongcan", name="红餐网", type="hotlist", platform="财经")

    batch = batch_from_items(source, [{"title": "x", "url": "https://example.com/x"}])

    assert batch.articles[0].platform == "红餐网"
    assert batch.articles[0].author == "红餐网"
    assert batch.metrics[0].platform == "红餐网"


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
