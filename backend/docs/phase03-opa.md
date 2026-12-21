# Phase 03 Block 3B — Local authorization policy service

OPA evaluates action permissions for the already verified client and scoped roles.
FastAPI first enforces its local role checks, then requires an explicit OPA allow
decision. Existing object ownership, session assignment and PostgreSQL RLS
remain independent mandatory checks. OPA does not authenticate worker tokens,
decide ownership, score evidence or approve qualifications/certification.

The read-only policy files are under infrastructure/opa. The authorization
matrix is version 0.1.0. Unknown actions default to deny. Missing, malformed or
unavailable decisions return HTTP 503; explicit denial returns HTTP 403.
No worker subject, evidence content, personal data or Keycloak token is sent
to OPA. A separate random local service token is stored in the ignored .env.

The OPA container is loopback-published and uses an API authorization policy:
only health and the specific authenticated decision endpoint are permitted.
Management and arbitrary data queries are denied. Source files are read-only
inside the container. No automatic policy updates occur.

Local setup: generate the token using python -m app.provision_policy in
backend, then start infrastructure/compose.policy.yml using backend/.env
as the Compose environment file. Run the Rego tests and python -m
app.verify_policy before pytest. API readiness also requires the expected
policy revision and a default-deny probe.

This is application action authorization for the demo, not the approved
occupational safety/outcome policy engine. Version matching is not policy
signing. Local logs contain action and decision but are not a persistent,
tamper-evident policy audit trail. Production still requires authenticated
encrypted service-to-service transport, secret separation, immutable signed
policy releases, policy decision audit retention, deployment hardening,
and a full review. The local HTTP transport is not for public deployment.
