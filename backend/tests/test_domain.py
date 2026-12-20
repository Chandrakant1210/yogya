from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db.session import get_db, get_engine
from app.main import app


@pytest.fixture
def client():
    connection = get_engine().connect()
    transaction = connection.begin()

    db = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False
    )

    def override_db():
        yield db

    app.dependency_overrides[get_db] = override_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def assessment(client):
    worker = client.post(
        "/api/v1/workers",
        json={
            "external_reference": f"DEMO-{uuid4()}",
            "preferred_language": "en"
        }
    )

    assert worker.status_code == 201

    trade = client.get(
        "/api/v1/trades/domestic-electrician"
    )

    assert trade.status_code == 200

    response = client.post(
        "/api/v1/assessments",
        json={
            "worker_id": worker.json()["id"],
            "trade_package_id": trade.json()["id"]
        }
    )

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def evidence_payload():
    return {
        "client_evidence_id": str(uuid4()),
        "requirement_id": "DEMO-E01",
        "media_type": "image",
        "sha256": "a" * 64,
        "size_bytes": 1024
    }


def test_trade_list(client):
    response = client.get("/api/v1/trades")
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_trade_disabled(client):
    response = client.get("/api/v1/trades/domestic-electrician")
    assert response.json()["certification_enabled"] is False
    assert response.json()["approved_for_assessment"] is False


def test_unknown_trade(client):
    assert client.get("/api/v1/trades/unknown").status_code == 404


def test_worker_creation(client):
    response = client.post(
        "/api/v1/workers",
        json={"external_reference": f"DEMO-{uuid4()}"}
    )

    assert response.status_code == 201

    worker_id = response.json()["id"]

    assert client.get(
        f"/api/v1/workers/{worker_id}"
    ).status_code == 200


def test_duplicate_worker(client):
    data = {"external_reference": f"DEMO-{uuid4()}"}

    assert client.post(
        "/api/v1/workers", json=data
    ).status_code == 201

    assert client.post(
        "/api/v1/workers", json=data
    ).status_code == 409


def test_non_demo_worker_rejected(client):
    response = client.post(
        "/api/v1/workers",
        json={"external_reference": "REAL-WORKER"}
    )

    assert response.status_code == 422


def test_assessment_created(client, assessment):
    assert assessment["status"] == "draft"
    assert assessment["certification_issued"] is False

    response = client.get(
        f'/api/v1/assessments/{assessment["id"]}'
    )

    assert response.status_code == 200


def test_certification_override_rejected(client):
    response = client.post(
        "/api/v1/assessments",
        json={
            "worker_id": str(uuid4()),
            "trade_package_id": str(uuid4()),
            "certification_issued": True
        }
    )

    assert response.status_code == 422


def test_unknown_assessment(client):
    response = client.get(
        f"/api/v1/assessments/{uuid4()}"
    )

    assert response.status_code == 404


def test_evidence_registration(client, assessment, evidence_payload):
    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    response = client.post(url, json=evidence_payload)

    assert response.status_code == 200
    assert response.json()["status"] == "metadata_only"

    assert len(client.get(url).json()) == 1


def test_evidence_replay(client, assessment, evidence_payload):
    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    first = client.post(url, json=evidence_payload)
    second = client.post(url, json=evidence_payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]

    assert len(client.get(url).json()) == 1


def test_conflicting_replay(client, assessment, evidence_payload):
    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    assert client.post(url, json=evidence_payload).status_code == 200

    evidence_payload["size_bytes"] = 2048

    assert client.post(url, json=evidence_payload).status_code == 409


def test_invalid_hash(client, assessment, evidence_payload):
    evidence_payload["sha256"] = "invalid"

    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    assert client.post(url, json=evidence_payload).status_code == 422


def test_invalid_requirement(client, assessment, evidence_payload):
    evidence_payload["requirement_id"] = "UNKNOWN"

    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    assert client.post(url, json=evidence_payload).status_code == 422


def test_invalid_media_type(client, assessment, evidence_payload):
    evidence_payload["media_type"] = "executable"

    url = f'/api/v1/assessments/{assessment["id"]}/evidence'

    assert client.post(url, json=evidence_payload).status_code == 422


def test_audit_history(client, assessment, evidence_payload):
    base = f'/api/v1/assessments/{assessment["id"]}'

    assert client.post(
        base + "/evidence",
        json=evidence_payload
    ).status_code == 200

    response = client.get(base + "/audit")

    assert response.status_code == 200

    events = response.json()

    types = {event["event_type"] for event in events}

    assert "demo_assessment_created" in types
    assert "evidence_metadata_registered" in types
