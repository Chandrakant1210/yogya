import time

import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.exceptions import PyJWKClientConnectionError, PyJWKClientError

from app.core import auth
from app.main import app

client = TestClient(app)
ME = "/api/v1/auth/me"


def test_no_credentials():
    for path in (ME, "/api/v1/trades", "/api/v1/workers/me",
                 "/api/v1/assessments/00000000-0000-0000-0000-000000000000"):
        response = client.get(path)
        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"


def test_valid_access_token(token_factory):
    response = client.get(ME, headers=token_factory(subject="synthetic-worker"))
    assert response.status_code == 200
    assert response.json() == {
        "subject": "synthetic-worker", "roles": ["worker"], "client_id": "yogya-worker"
    }


@pytest.mark.parametrize("overrides", [
    {"iss": "https://wrong.invalid/realms/yogya"},
    {"aud": "wrong-api"},
    {"typ": "ID"},
    {"azp": "unknown-client"},
    {"sub": ""},
    {"sub": "x" * 101},
    {"realm_access": {"roles": "worker"}},
    {"iat": None},
])
def test_invalid_claims(token_factory, overrides):
    assert client.get(ME, headers=token_factory(overrides=overrides)).status_code == 401


@pytest.mark.parametrize("field", ["exp", "iat", "iss", "aud", "sub", "azp", "typ"])
def test_required_claim(token_factory, field):
    assert client.get(ME, headers=token_factory(remove=(field,))).status_code == 401


def test_expired(token_factory):
    now = int(time.time())
    assert client.get(ME, headers=token_factory(
        overrides={"iat": now - 100, "exp": now - 1}
    )).status_code == 401


def test_not_yet_valid(token_factory):
    assert client.get(ME, headers=token_factory(
        overrides={"nbf": int(time.time()) + 100}
    )).status_code == 401


def test_invalid_signature(token_factory):
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    assert client.get(ME, headers=token_factory(key=other)).status_code == 401


def test_algorithm_confusion(token_factory):
    headers = token_factory(key="test-key-" * 8, algorithm="HS256")
    assert client.get(ME, headers=headers).status_code == 401


def test_malformed_token():
    assert client.get(ME, headers={"Authorization": "Bearer invalid"}).status_code == 401


def test_client_role_scope(token_factory):
    assert client.get(ME, headers=token_factory(
        roles=("assessor",), client_id="yogya-worker"
    )).status_code == 403
    assert client.get(ME, headers=token_factory(
        roles=("worker",), client_id="yogya-assessor"
    )).status_code == 403


def test_keycloak_default_roles_do_not_grant_access(token_factory):
    assert client.get(ME, headers=token_factory(
        roles=("default-roles-yogya", "offline_access")
    )).status_code == 403


def test_jwks_unavailable(token_factory, monkeypatch):
    def unavailable(_):
        raise PyJWKClientConnectionError("synthetic failure")

    monkeypatch.setattr(auth, "resolve_signing_key", unavailable)
    assert client.get(ME, headers=token_factory()).status_code == 503


def test_unknown_key(token_factory, monkeypatch):
    def unknown(_):
        raise PyJWKClientError("synthetic unknown key")

    monkeypatch.setattr(auth, "resolve_signing_key", unknown)
    assert client.get(ME, headers=token_factory()).status_code == 401
