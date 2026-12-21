import json
import secrets
from pathlib import Path

import httpx
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / "backend/.env"
REALM_FILE = Path(__file__).with_name("realm.json")

BASE = "http://localhost:8081"
REALM = "yogya"

ROLES = [
    "worker",
    "assessor",
    "senior_assessor",
    "trade_admin",
    "auditor",
    "system_admin"
]


def main():
    settings = dotenv_values(ENV_FILE)
    configuration = json.loads(
        REALM_FILE.read_text(encoding="utf-8")
    )

    with httpx.Client(timeout=30, trust_env=False) as client:
        response = client.post(
            f"{BASE}/realms/master/protocol/openid-connect/token",
            data={
                "grant_type": "password",
                "client_id": "admin-cli",
                "username": settings[
                    "YOGYA_KEYCLOAK_ADMIN_USERNAME"
                ],
                "password": settings[
                    "YOGYA_KEYCLOAK_ADMIN_PASSWORD"
                ]
            }
        )

        response.raise_for_status()

        client.headers["Authorization"] = (
            "Bearer " + response.json()["access_token"]
        )

        def request(method, path, expected=(200,), **kwargs):
            response = client.request(
                method,
                BASE + path,
                **kwargs
            )

            if response.status_code not in expected:
                raise RuntimeError(
                    f"{method} {path}: HTTP {response.status_code}"
                )

            return response

        prefix = f"/admin/realms/{REALM}"

        existing = request(
            "GET",
            prefix,
            expected=(200, 404)
        )

        if existing.status_code == 404:
            request(
                "POST",
                "/admin/realms",
                expected=(201,),
                json=configuration
            )

            print("Created realm:", REALM)
        else:
            print("Existing realm:", REALM)

        actual = request("GET", prefix).json()

        assert actual["enabled"] is True
        assert actual["registrationAllowed"] is False
        assert actual["bruteForceProtected"] is True
        assert actual["accessTokenLifespan"] == 300

        print("PASS: Realm configuration")

        role_objects = {}

        for role in ROLES:
            role_objects[role] = request(
                "GET",
                f"{prefix}/roles/{role}"
            ).json()

            print("PASS: Role", role)

        for expected in configuration["clients"]:
            client_id = expected["clientId"]

            matches = request(
                "GET",
                f"{prefix}/clients",
                params={"clientId": client_id}
            ).json()

            assert len(matches) == 1, client_id

            current = request(
                "GET",
                f"{prefix}/clients/{matches[0]['id']}"
            ).json()

            assert current["directAccessGrantsEnabled"] is False
            assert current["implicitFlowEnabled"] is False

            if expected["publicClient"]:
                assert current["publicClient"] is True
                assert current["standardFlowEnabled"] is True
                assert current["fullScopeAllowed"] is False

                assert current["attributes"][
                    "pkce.code.challenge.method"
                ] == "S256"

                assert set(current["redirectUris"]) == set(
                    expected["redirectUris"]
                )

                client_uuid = current["id"]

                mappings = request(
                    "GET",
                    f"{prefix}/clients/{client_uuid}/"
                    "scope-mappings/realm"
                ).json()

                existing_names = {
                    item["name"] for item in mappings
                }

                allowed_roles = (
                    ["worker"]
                    if client_id == "yogya-worker"
                    else [role for role in ROLES if role != "worker"]
                )

                unexpected = existing_names - set(allowed_roles)

                if unexpected:
                    raise RuntimeError(
                        f"Unexpected role scopes: {client_id}"
                    )

                missing = [
                    role_objects[role]
                    for role in allowed_roles
                    if role not in existing_names
                ]

                if missing:
                    request(
                        "POST",
                        f"{prefix}/clients/{client_uuid}/"
                        "scope-mappings/realm",
                        expected=(204,),
                        json=missing
                    )

                verified = request(
                    "GET",
                    f"{prefix}/clients/{client_uuid}/"
                    "scope-mappings/realm"
                ).json()

                assert {
                    item["name"] for item in verified
                } == set(allowed_roles)

                mappers = request(
                    "GET",
                    f"{prefix}/clients/{client_uuid}/"
                    "protocol-mappers/models"
                ).json()

                assert any(
                    item["protocolMapper"] == "oidc-audience-mapper"
                    and item["config"].get(
                        "included.client.audience"
                    ) == "yogya-api"
                    and item["config"].get(
                        "access.token.claim"
                    ) == "true"
                    for item in mappers
                )

            else:
                assert current["bearerOnly"] is True
                assert current["standardFlowEnabled"] is False
                assert current["serviceAccountsEnabled"] is False

            print("PASS: Client", client_id)

        for role in ROLES:
            username = f"demo-{role.replace('_', '-')}"
            password_key = (
                f"YOGYA_DEMO_{role.upper()}_PASSWORD"
            )

            users = request(
                "GET",
                f"{prefix}/users",
                params={
                    "username": username,
                    "exact": "true"
                }
            ).json()

            if not users:
                password = settings.get(password_key)

                if not password:
                    password = secrets.token_hex(24)

                    with ENV_FILE.open(
                        "a", encoding="utf-8"
                    ) as file:
                        file.write(
                            f"\n{password_key}={password}\n"
                        )

                request(
                    "POST",
                    f"{prefix}/users",
                    expected=(201,),
                    json={
                        "username": username,
                        "enabled": True,
                        "firstName": "Demo",
                        "lastName": role,
                        "email": f"{username}@example.invalid",
                        "credentials": [
                            {
                                "type": "password",
                                "value": password,
                                "temporary": False
                            }
                        ]
                    }
                )

                users = request(
                    "GET",
                    f"{prefix}/users",
                    params={
                        "username": username,
                        "exact": "true"
                    }
                ).json()

            assert len(users) == 1

            user_id = users[0]["id"]

            mappings = request(
                "GET",
                f"{prefix}/users/{user_id}/role-mappings/realm"
            ).json()

            assigned = {
                item["name"] for item in mappings
            } & set(ROLES)

            if assigned - {role}:
                raise RuntimeError(
                    f"Unexpected roles for {username}"
                )

            if role not in assigned:
                request(
                    "POST",
                    f"{prefix}/users/{user_id}/role-mappings/realm",
                    expected=(204,),
                    json=[role_objects[role]]
                )

            effective = request(
                "GET",
                f"{prefix}/users/{user_id}/"
                "role-mappings/realm/composite"
            ).json()

            assert {
                item["name"] for item in effective
            } & set(ROLES) == {role}

            print("PASS: Demo identity", username)

    with httpx.Client(timeout=15, trust_env=False) as client:
        discovery = client.get(
            f"{BASE}/realms/{REALM}/"
            ".well-known/openid-configuration"
        )

        discovery.raise_for_status()

        metadata = discovery.json()

        assert metadata["issuer"] == (
            f"{BASE}/realms/{REALM}"
        )

        assert "S256" in metadata[
            "code_challenge_methods_supported"
        ]

        jwks = client.get(metadata["jwks_uri"])
        jwks.raise_for_status()

        assert jwks.json()["keys"]

        print("PASS: Yogya OIDC discovery")
        print("PASS: Public signing keys available")

    print("\nYOGYA IDENTITY CONFIGURATION VERIFIED")


if __name__ == "__main__":
    main()
