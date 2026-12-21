import time

import pytest
import requests
import yaml

from ayx_growth_intel.api.main import create_app
from ayx_growth_intel.runtime_logging import classify_collection_error, error_details
from ayx_growth_intel.storage import Repository
from auth_test_utils import authenticated_client


@pytest.fixture(autouse=True)
def isolate_auth_database(tmp_path, monkeypatch):
    monkeypatch.setenv("AYX_AUTH_DB_PATH", str(tmp_path / "auth.db"))


def test_tls_eof_is_classified_as_network_tls_error() -> None:
    error = requests.RequestException("SSLError(SSLEOFError: UNEXPECTED_EOF_WHILE_READING)")

    assert classify_collection_error(error) == "network_tls_eof"
    assert error_details(error, time.perf_counter())["error_category"] == "network_tls_eof"


def test_runtime_logs_are_structured_and_filterable(tmp_path) -> None:
    repo = Repository(tmp_path / "test.db")
    repo.record_runtime_log(
        "ERROR",
        "collection",
        "source_failed",
        "TLS connection closed",
        job_id=12,
        source_id="wallstreetcn-hot",
        details={"error_category": "network_tls_eof", "duration_ms": 820},
    )

    logs = repo.latest_runtime_logs(level="ERROR", source_id="wallstreetcn-hot", job_id=12)

    assert len(logs) == 1
    assert logs[0]["details"] == {"error_category": "network_tls_eof", "duration_ms": 820}


def test_runtime_logs_api_returns_records(tmp_path) -> None:
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["app"]["database_path"] = str(tmp_path / "test.db")
    test_config = tmp_path / "sources.yaml"
    test_config.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    repo = Repository(tmp_path / "test.db")
    repo.record_runtime_log("WARNING", "collection", "job_completed", "partial", details={"failures": 1})

    response = authenticated_client(create_app(str(test_config))).get("/api/runtime-logs?level=WARNING")

    assert response.status_code == 200
    assert response.json()[0]["event"] == "job_completed"
    assert response.json()[0]["details"] == {"failures": 1}


