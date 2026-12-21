import logging

import httpx
from fastapi import Depends, HTTPException

from app.core.auth import Identity, require_roles
from app.core.config import settings

POLICY_VERSION = "0.1.0"
DECISION_PATH = "/v1/data/yogya/authz/decision"
logger = logging.getLogger(__name__)


class PolicyUnavailable(RuntimeError):
    pass


def post_policy(input_data: dict) -> dict:
    if not settings.opa_token or len(settings.opa_token) != 64:
        raise PolicyUnavailable("Policy service token is not configured")
    # This phase deliberately binds to a local-only policy sidecar.
    if settings.opa_url.rstrip("/") != "http://127.0.0.1:8181":
        raise PolicyUnavailable("Policy service endpoint is not the approved local endpoint")
    try:
        with httpx.Client(timeout=2.0, trust_env=False, follow_redirects=False) as client:
            response = client.post(
                settings.opa_url.rstrip("/") + DECISION_PATH,
                headers={"Authorization": f"Bearer {settings.opa_token}"},
                json={"input": input_data},
            )
            response.raise_for_status()
            return response.json()
    except (httpx.HTTPError, ValueError, TypeError):
        raise PolicyUnavailable("Policy service unavailable") from None


def evaluate_action(action: str, roles, client_id: str) -> bool:
    # No user identifiers, access tokens, evidence or worker declarations sent to OPA.
    response = post_policy({
        "action": action,
        "roles": sorted(roles),
        "client_id": client_id,
    })
    decision = response.get("result") if isinstance(response, dict) else None
    if (
        not isinstance(decision, dict)
        or type(decision.get("allow")) is not bool
        or decision.get("policy_version") != POLICY_VERSION
    ):
        raise PolicyUnavailable("Policy service returned an invalid decision")
    allowed = decision["allow"]
    logger.info(
        "policy_decision action=%s allow=%s version=%s", action, allowed, POLICY_VERSION
    )
    return allowed


def require_action(action: str, *allowed_roles: str):
    def dependency(identity: Identity = Depends(require_roles(*allowed_roles))) -> Identity:
        try:
            allowed = evaluate_action(action, identity.roles, identity.client_id)
        except PolicyUnavailable:
            raise HTTPException(503, "Policy verification temporarily unavailable") from None

        if not allowed:
            raise HTTPException(403, "Policy denied this action")
        return identity

    return dependency


def policy_ready():
    try:
        # Verify that the expected policy version is loaded and fails closed.
        return evaluate_action("health.probe", (), "health-probe") is False
    except PolicyUnavailable:
        return False
