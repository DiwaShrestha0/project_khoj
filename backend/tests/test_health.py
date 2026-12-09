"""Smoke tests for the liveness endpoint."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"]


def test_health_is_not_versioned() -> None:
    assert client.get("/health").status_code == 200
    assert client.get("/api/v1/health").status_code == 404
