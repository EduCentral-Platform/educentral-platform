from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import main

client = TestClient(main.app)


def test_health_with_postgresql():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_when_postgresql_is_unavailable(monkeypatch):
    def unavailable():
        raise OperationalError(None, None, OSError("connection refused"))

    monkeypatch.setattr(main, "check_database", unavailable)
    response = client.get("/api/v1/health")
    assert response.status_code == 503
