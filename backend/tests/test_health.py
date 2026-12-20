from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"] == "Yogya API"


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_certification_disabled():
    response = client.get("/api/v1/health")
    assert response.json()["certification_enabled"] is False


def test_openapi():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]


def test_unknown_endpoint():
    response = client.get("/unknown")
    assert response.status_code == 404
