from fastapi.testclient import TestClient

from educentral.main import app


def test_health_returns_ok() -> None:
    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "educentral-api",
        "version": "0.1.0",
    }
