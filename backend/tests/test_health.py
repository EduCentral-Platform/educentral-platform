import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from educentral.api.routes import health as health_route
from educentral.main import app

client = TestClient(app)


@pytest.fixture
def database_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(health_route, "check_database", lambda: None)


def test_health_returns_ok(database_ok: None) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "educentral-api",
        "version": "0.1.0",
    }


def test_health_returns_503_when_database_is_down(monkeypatch: pytest.MonkeyPatch) -> None:
    def unavailable() -> None:
        raise OperationalError(None, None, OSError("connection refused"))

    monkeypatch.setattr(health_route, "check_database", unavailable)

    response = client.get("/api/v1/health")

    assert response.status_code == 503
