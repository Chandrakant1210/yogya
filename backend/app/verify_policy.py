"""Live local OPA startup and API-authorization smoke test."""

import time

import httpx

from app.core.config import settings
from app.core.policy import DECISION_PATH, evaluate_action, policy_ready


def main():
    for _ in range(30):
        if policy_ready():
            break
        time.sleep(1)
    else:
        raise SystemExit("OPA did not become ready; inspect its logs locally.")

    assert evaluate_action("worker.create", ("worker",), "yogya-worker")
    assert not evaluate_action("audit.read", ("worker",), "yogya-worker")
    assert not evaluate_action("certification.issue", ("system_admin",), "yogya-assessor")

    with httpx.Client(timeout=3, trust_env=False) as client:
        base = settings.opa_url.rstrip("/")
        payload = {"input": {
            "client_id": "yogya-worker", "roles": ["worker"], "action": "worker.create",
        }}
        response = client.post(base + DECISION_PATH, json=payload)
        assert response.status_code in (401, 403)
        headers = {"Authorization": f"Bearer {settings.opa_token}"}
        # An intentionally invalid policy body cannot mutate even if permissions fail.
        blocked = client.put(base + "/v1/policies/yogya-probe", headers=headers, content="")
        assert blocked.status_code in (401, 403)
        assert client.get(base + "/v1/data", headers=headers).status_code in (401, 403)

    print("PASS: OPA policy revision and local service ready")
    print("PASS: Role allow/deny and certification deny")
    print("PASS: Anonymous queries and policy mutations blocked")


if __name__ == "__main__":
    main()
