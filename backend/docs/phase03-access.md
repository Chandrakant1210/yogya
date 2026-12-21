# Phase 03 Block 2B: Identity and access (local demo)

- Keycloak issuer and API audience are configured using YOGYA_OIDC_ISSUER and
  YOGYA_OIDC_AUDIENCE. The API verifies signed access tokens with the configured
  issuer's JWKS. Only RS256, the two Yogya clients and recognized scoped realm
  roles are accepted.
- Token subject is the server-assigned worker ownership identity. One worker
  profile per subject. Existing unowned demo workers remain unowned; there is
  no automatic linking based on a user-supplied reference.
- Worker: create/read own profile, create/read own demo assessments, register
  and list own evidence metadata. Staff: read only on explicitly granted
  assessment sessions (assessor, senior assessor or auditor). Worker cannot
  read audit history. Trade and system administrators have no implicit
  evidence access. All six roles can read draft trade configurations.
- The assessment_access table is an internal assignment store. No public
  grant-management route exists yet. Tests insert synthetic grants through
  their isolated database transaction. Production assignment administration
  and revocation workflow remain pending.
- Audit records use authenticated subject for new API events. Legacy audit
  records are unchanged. This is not yet a hash-chained audit trail.
- API-level authorization is implemented by this block; DB RLS, restricted
  database runtime roles, OPA, production HTTPS, live authorization-code/PKCE
  testing, token revocation controls and full security review remain pending.
- Public endpoints: root, health, readiness, OpenAPI and documentation in
  development. All operational domain endpoints require authentication.
- No real worker evidence and no official assessment/certification. Trade
  package remains draft and certification remains disabled.
