from dataclasses import dataclass
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError, PyJWKClientConnectionError, PyJWKClientError

from app.core.config import settings

CLIENT_ROLES = {
    "yogya-worker": frozenset({"worker"}),
    "yogya-assessor": frozenset({
        "assessor", "senior_assessor", "trade_admin", "auditor", "system_admin"
    }),
}
ALL_ROLES = frozenset().union(*CLIENT_ROLES.values())
REVIEW_ROLES = frozenset({"assessor", "senior_assessor"})
AUDIT_ROLES = REVIEW_ROLES | {"auditor"}
READ_ROLES = AUDIT_ROLES | {"worker"}
bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Identity:
    subject: str
    roles: frozenset[str]
    client_id: str


def unauthorized():
    return HTTPException(
        status_code=401,
        detail="Invalid or missing access token",
        headers={"WWW-Authenticate": "Bearer"},
    )


@lru_cache(maxsize=1)
def jwks_client():
    # Fetch only from the configured issuer, never from a token-provided URL.
    return PyJWKClient(
        settings.oidc_issuer.rstrip("/") + "/protocol/openid-connect/certs",
        cache_jwk_set=True,
        lifespan=300,
        timeout=5,
    )


def resolve_signing_key(token: str):
    return jwks_client().get_signing_key_from_jwt(token).key


def get_current_identity(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> Identity:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized()
    token = credentials.credentials
    if len(token) > 16384:
        raise unauthorized()
    try:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        if (
            header.get("alg") != "RS256"
            or not isinstance(kid, str)
            or not kid
            or len(kid) > 256
        ):
            raise unauthorized()
        key = resolve_signing_key(token)
        claims = jwt.decode(
            token,
            key=key,
            algorithms=["RS256"],
            audience=settings.oidc_audience,
            issuer=settings.oidc_issuer,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "azp", "typ"]},
        )
        if claims["typ"] != "Bearer":
            raise unauthorized()
        client_id = claims["azp"]
        if not isinstance(client_id, str) or client_id not in CLIENT_ROLES:
            raise unauthorized()
        subject = claims["sub"]
        if (
            not isinstance(subject, str)
            or not subject
            or len(subject) > 100
            or subject != subject.strip()
            or not subject.isprintable()
        ):
            raise unauthorized()
        for field in ("exp", "iat", "nbf"):
            if field in claims and type(claims[field]) is not int:
                raise unauthorized()
        access = claims.get("realm_access", {})
        if not isinstance(access, dict):
            raise unauthorized()
        roles = access.get("roles", [])
        if not isinstance(roles, list) or not all(isinstance(role, str) for role in roles):
            raise unauthorized()
        # Enforce the client-specific role allowlist as defense in depth.
        return Identity(subject, frozenset(roles) & CLIENT_ROLES[client_id], client_id)
    except PyJWKClientConnectionError:
        raise HTTPException(503, "Identity verification temporarily unavailable") from None
    except (InvalidTokenError, PyJWKClientError, ValueError, TypeError, OverflowError):
        raise unauthorized() from None


def require_roles(*allowed: str):
    permitted = frozenset(allowed)

    def dependency(identity: Identity = Depends(get_current_identity)) -> Identity:
        if not identity.roles & permitted:
            raise HTTPException(403, "Insufficient role")
        return identity

    return dependency
