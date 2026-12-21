import httpx
import pytest
from fastapi.testclient import TestClient

from app.core import policy
from app.main import app

client = TestClient(app)
ME = "/api/v1/auth/me"


def test_live_role_matrix():
    expected = {
        "identity.read": {"worker", "assessor", "senior_assessor", "auditor",
                          "trade_admin", "system_admin"},
        "trade.read": {"worker", "assessor", "senior_assessor", "auditor",
                       "trade_admin", "system_admin"},
        "worker.create": {"worker"},
        "worker.read": {"worker"},
        "assessment.create": {"worker"},
        "assessment.read": {"worker", "assessor", "senior_assessor", "auditor"},
        "evidence.create": {"worker"},
        "evidence.read": {"worker", "assessor", "senior_assessor", "auditor"},
        "audit.read": {"assessor", "senior_assessor", "auditor"},
        "certification.issue": set(),
    }
    roles = expected["identity.read"]
    for action, allowed in expected.items():
        for role in roles:
            client_id = "yogya-worker" if role == "worker" else "yogya-assessor"
            assert policy.evaluate_action(action, (role,), client_id) == (role in allowed)
    assert not policy.evaluate_action("worker.create", ("worker",), "yogya-assessor")
    assert not policy.evaluate_action("trade.read", (), "yogya-worker")


def test_required_opa_even_for_valid_role(token_factory, monkeypatch):
    monkeypatch.setattr(policy, "post_policy", lambda _: {
        "result": {"allow": False, "policy_version": policy.POLICY_VERSION}
    })
    assert client.get(ME, headers=token_factory()).status_code == 403


@pytest.mark.parametrize("response", [
    {}, {"result": True}, {"result": {"allow": "true", "policy_version": "0.1.0"}},
    {"result": {"allow": True, "policy_version": "unexpected"}},
])
def test_invalid_policy_response_fails_closed(token_factory, monkeypatch, response):
    monkeypatch.setattr(policy, "post_policy", lambda _: response)
    assert client.get(ME, headers=token_factory()).status_code == 503


def test_service_failure_fails_closed(token_factory, monkeypatch):
    def unavailable(*args, **kwargs):
        raise httpx.ConnectError("synthetic policy outage")
    monkeypatch.setattr(httpx.Client, "post", unavailable)
    assert client.get(ME, headers=token_factory()).status_code == 503


def test_policy_ready():
    assert policy.policy_ready()


def test_policy_unavailable_readiness(monkeypatch):
    monkeypatch.setattr(policy, "post_policy", lambda _: {})
    assert client.get("/api/v1/ready").status_code == 503


def test_protected_write_never_reaches_db_after_policy_denial(token_factory, monkeypatch):
    from app.db.session import get_db

    def forbidden_db():
        pytest.fail("Database dependency executed after policy denial")

    monkeypatch.setattr(policy, "post_policy", lambda _: {
        "result": {"allow": False, "policy_version": policy.POLICY_VERSION}
    })
    app.dependency_overrides[get_db] = forbidden_db
    try:
        response = client.post(
            "/api/v1/workers",
            headers=token_factory(),
            json={"external_reference": "DEMO-POLICY-DENIED"},
        )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.pop(get_db, None)
