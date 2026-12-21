import time
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from app.core import auth
from app.core.config import settings


@pytest.fixture(scope="session")
def signing_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def token_factory(monkeypatch, signing_key):
    monkeypatch.setattr(auth, "resolve_signing_key", lambda _: signing_key.public_key())

    def create(subject=None, roles=("worker",), client_id="yogya-worker",
               *, overrides=None, remove=(), key=None, algorithm="RS256"):
        now = int(time.time())
        payload = {
            "sub": subject or str(uuid4()),
            "iss": settings.oidc_issuer,
            "aud": settings.oidc_audience,
            "azp": client_id,
            "typ": "Bearer",
            "iat": now,
            "exp": now + 300,
            "realm_access": {"roles": list(roles)},
        }
        payload.update(overrides or {})
        for field in remove:
            payload.pop(field, None)
        token = jwt.encode(
            payload, key if key is not None else signing_key,
            algorithm=algorithm, headers={"kid": "synthetic-test-key"},
        )
        return {"Authorization": f"Bearer {token}"}

    return create
