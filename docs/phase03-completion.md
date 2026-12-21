# Phase 03 - Identity and Access Security

## Status

Development security foundation implemented.
Production security approval remains pending.

## Implemented components

- Keycloak identity provider
- OAuth 2.0 and OpenID Connect
- Authorization Code flow with PKCE S256
- RS256 JWT signature and claim validation
- Client-specific role restrictions
- Role-based API authorization
- Worker identity binding
- Explicit assessor access assignments
- Restricted PostgreSQL runtime credentials
- PostgreSQL row-level security
- OPA authorization policies
- Fail-closed authorization
- Authenticated audit actor attribution

## Application roles

- worker
- assessor
- senior_assessor
- trade_admin
- auditor
- system_admin

## Local infrastructure

| Service | Port |
|---|---|
| FastAPI | 8001 |
| PostgreSQL | 5433 |
| Keycloak | 8081 |
| OPA | 8181 |
| Assessor callback | 3001 |

## Verification results

| Suite | Passed |
|---|---|
| Backend pytest | 67/67 |
| OPA Rego | 8/8 |
| Trade configuration | 21/21 |
| Total automated tests | 96/96 |

Additional verification:

- Real assessor PKCE login passed.
- Real Keycloak access token validation passed.
- Missing and tampered tokens rejected.
- Unauthorized worker creation rejected.
- Authenticated protected requests return HTTP 503 during OPA outage.
- Backend liveness maintained during OPA outage.
- Authenticated access restored after OPA recovery.
- Database migrations consistent.
- Frontend lint and production build passed.
- Environment file ignored and untracked.

## Known limitations

- Actual access-token expiration result awaits confirmation.
- Native Flutter worker authentication is not implemented or verified.
- Real multi-worker identity isolation testing remains pending.
- Automated isolation tests use synthetic signed tokens.
- Keycloak development mode is not production hardened.
- Production TLS and secret management remain pending.
- Starlette reports a non-blocking httpx deprecation warning.
- RLS depends on trusted application identity context.
- OPA authorization is separate from occupational safety evaluation.
- Audit events are not yet cryptographically hash-chained.
- DPDP Act compliance requires legal review.
- Official occupational criteria require authority verification.

## Certification boundary

Yogya does not issue official certificates at this stage.

The Domestic Electrician trade configuration remains draft-only.
Historical performance criteria are not approved assessment criteria.
AI cannot certify workers or override human assessors.

## Detailed documentation

- backend/docs/phase03-access.md
- backend/docs/phase03-rls.md
- backend/docs/phase03-opa.md
