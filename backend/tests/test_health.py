"""M1 后端骨架接口测试."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_entry_info():
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["service"] == "ReplayGuard"
    assert body["docs"] == "/docs"


def test_health_returns_ok():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "replayguard-api"
    assert body["version"] == "0.1.0"


def test_docs_and_openapi_available():
    assert client.get("/docs").status_code == 200
    openapi = client.get("/openapi.json")
    assert openapi.status_code == 200
    assert "/api/health" in openapi.json()["paths"]


def test_system_info_contains_litemall_url():
    resp = client.get("/api/system/info")
    assert resp.status_code == 200
    assert "litemall_base_url" in resp.json()


def test_db_health_ok(monkeypatch):
    monkeypatch.setattr("app.api.routes.check_database", lambda: {"status": "ok"})
    resp = client.get("/api/health/db")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_db_health_unavailable(monkeypatch):
    monkeypatch.setattr(
        "app.api.routes.check_database",
        lambda: {"status": "error", "detail": "connection refused"},
    )
    resp = client.get("/api/health/db")
    assert resp.status_code == 503
    assert resp.json()["detail"]["status"] == "error"
