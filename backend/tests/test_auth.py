from __future__ import annotations

import yaml
from fastapi.testclient import TestClient

from ayx_growth_intel.api.main import create_app
from ayx_growth_intel.auth import AuthError, AuthStore


def test_password_requires_ten_characters_with_letters_and_digits(tmp_path) -> None:
    store = AuthStore(tmp_path / "auth.db")
    for password in ("abc123456", "abcdefghij", "1234567890"):
        try:
            store.create_admin("owner", "owner@example.com", password)
        except AuthError:
            pass
        else:
            raise AssertionError("invalid password was accepted")


def test_admin_setup_is_one_time_and_session_can_be_revoked(tmp_path) -> None:
    store = AuthStore(tmp_path / "auth.db")
    assert store.setup_required()
    created = store.create_admin("owner", "Owner@Example.com", "StrongPass123")
    assert created == {"username": "owner", "email": "owner@example.com"}
    assert not store.setup_required()
    try:
        store.create_admin("other", "other@example.com", "AnotherPass123")
    except AuthError:
        pass
    else:
        raise AssertionError("second admin setup was accepted")

    token, admin = store.authenticate("OWNER", "StrongPass123")
    assert admin["email"] == "owner@example.com"
    assert store.get_admin(token) == admin
    store.revoke(token)
    assert store.get_admin(token) is None


def test_auth_api_initialization_login_and_protected_routes(tmp_path, monkeypatch) -> None:
    config = yaml.safe_load(open("config/sources.yaml", encoding="utf-8"))
    config["app"]["database_path"] = str(tmp_path / "business.db")
    config_path = tmp_path / "sources.yaml"
    config_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
    monkeypatch.setenv("AYX_AUTH_DB_PATH", str(tmp_path / "auth.db"))
    monkeypatch.setenv("AYX_SCHEDULER_TOKEN", "test-scheduler-secret")
    client = TestClient(create_app(str(config_path)))
    anonymous = TestClient(create_app(str(config_path)))

    assert client.get("/health").status_code == 200
    assert client.get("/overview").status_code == 401
    assert client.get("/settings/config").status_code == 401
    assert client.get("/api/auth/status").json() == {"setup_required": True}
    invalid = client.post("/api/auth/setup", json={"username": "owner", "email": "owner@example.com", "password": "short123"})
    assert invalid.status_code == 400
    setup = client.post("/api/auth/setup", json={"username": "owner", "email": "owner@example.com", "password": "StrongPass123"})
    assert setup.status_code == 200
    assert client.get("/api/auth/status").json() == {"setup_required": False}
    assert client.get("/overview").status_code == 401
    assert client.post("/api/auth/setup", json={"username": "other", "email": "other@example.com", "password": "AnotherPass123"}).status_code == 400

    login = client.post("/api/auth/login", json={"username": "owner", "password": "StrongPass123"})
    assert login.status_code == 200
    assert "httponly" in login.headers["set-cookie"].lower()
    assert client.get("/api/auth/me").json()["username"] == "owner"
    assert client.get("/overview").status_code == 200
    assert anonymous.post("/collect/run-all").status_code == 401
    missing = client.get("/route-that-does-not-exist")
    assert missing.status_code == 404
    logs = client.get("/api/runtime-logs?level=WARNING").json()
    assert any(log["details"].get("path") == "/route-that-does-not-exist" for log in logs)

    client.post("/api/auth/logout")
    assert client.get("/overview").status_code == 401

