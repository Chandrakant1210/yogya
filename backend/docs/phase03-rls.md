# Phase 03 Block 3A — Restricted runtime and row security

The API uses the separate non-owner PostgreSQL login yogya_app.
YOGYA_DATABASE_URL remains the development operator connection for Alembic,
seeding and isolated administrative tests. YOGYA_RUNTIME_DATABASE_URL is
generated in the ignored backend/.env by python -m app.provision_runtime.

Run migration first, then the provisioning command. No automatic fallback to
operator credentials is permitted. The runtime role starts without LOGIN,
and provisioning will not reuse a role with elevated privileges.

The verified token subject and scoped roles are set transaction-locally on
each ORM transaction. Pool reuse must not preserve another worker's context.
A missing identity exposes no worker or assessment rows. All seven domain
tables enable row security. Draft trades are read-only for recognized roles,
workers own their profiles and sessions, and staff must have explicit
session grants. Workers can append scoped audit events but cannot read them.
The runtime role cannot grant assignments, modify/delete records, or use
rubric score storage yet. The existing operator role remains privileged.

Existing rows and certification-disabled constraints are retained. Existing
unbound worker rows remain unavailable to the application.

Threat boundary: transaction settings are trusted server-side context, not
a defense against arbitrary SQL execution with stolen runtime credentials.
Production must separate operator secrets from the API process, prevent SQL
injection, restrict network access, monitor grants, and complete security
testing. This is local development only. No real worker data.

The previous domain tests use rollback-only operator transactions to insert
test grants; additional tests exercise the actual restricted API and RLS.
The added live database test temporarily commits randomly identified synthetic
records and cleans up those exact principals in a finally block.

OPA policy enforcement and live Keycloak authorization-code flow testing are
separate follow-up steps. No occupational or certification rules are enabled.
