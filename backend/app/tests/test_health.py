"""Phase 1 tests for health endpoint, standardized response envelope, and error handling."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_healthy_status() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["message"] == "Service is healthy"
    assert payload["data"]["status"] == "healthy"
    assert payload["data"]["database"] == "connected"


def test_health_endpoint_reports_503_when_database_unreachable(monkeypatch) -> None:
    def _fail_db() -> bool:
        raise RuntimeError("DB down")

    monkeypatch.setattr("app.main.check_database_connection", _fail_db)
    response = client.get("/api/health")
    assert response.status_code == 503
    payload = response.json()
    assert payload["success"] is False
    assert payload["error"]["code"] == "DATABASE_UNAVAILABLE"


def test_openapi_docs_are_exposed() -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/api/health" in response.json()["paths"]


def test_database_url_normalizes_postgres_schemes_to_psycopg() -> None:
    from app.core.config import Settings

    assert (
        Settings(DATABASE_URL="postgres://u:p@host:5432/db").DATABASE_URL
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert (
        Settings(DATABASE_URL="postgresql://u:p@host:5432/db").DATABASE_URL
        == "postgresql+psycopg://u:p@host:5432/db"
    )
    assert (
        Settings(DATABASE_URL="postgresql+psycopg://u:p@host:5432/db").DATABASE_URL
        == "postgresql+psycopg://u:p@host:5432/db"
    )
