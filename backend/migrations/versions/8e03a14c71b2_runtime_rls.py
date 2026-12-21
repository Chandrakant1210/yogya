"""Restrict the local application database role and enforce identity-based RLS."""

from alembic import op

revision = "8e03a14c71b2"
down_revision = "7d03a11b92c1"
branch_labels = None
depends_on = None

TABLES = (
    "trade_packages", "workers", "assessment_sessions", "assessment_access",
    "evidence_records", "rubric_scores", "audit_events",
)
SUBJECT = "NULLIF(current_setting('yogya.subject', true), '')"
ROLES = "string_to_array(COALESCE(current_setting('yogya.roles', true), ''), ',')"
WORKER = f"'worker' = ANY({ROLES})"
STAFF = f"{ROLES} && ARRAY['assessor','senior_assessor','auditor']::text[]"
ANY_ROLE = (
    f"{ROLES} && ARRAY['worker','assessor','senior_assessor',"
    "'auditor','trade_admin','system_admin']::text[]"
)

POLICIES = (
    ("trade_packages", "trade_read", "SELECT", f"{SUBJECT} IS NOT NULL AND {ANY_ROLE}"),
    ("workers", "worker_read", "SELECT", f"{WORKER} AND identity_subject = {SUBJECT}"),
    ("workers", "worker_create", "INSERT", f"{WORKER} AND identity_subject = {SUBJECT}"),
    ("assessment_access", "grant_read", "SELECT",
     f"{STAFF} AND subject = {SUBJECT} AND role = ANY({ROLES})"),
    ("assessment_sessions", "assessment_read", "SELECT", f"""
        (
            {WORKER} AND EXISTS (
                SELECT 1 FROM public.workers w WHERE w.id = worker_id
                AND w.identity_subject = {SUBJECT}
            )
        ) OR (
            {STAFF} AND EXISTS (
                SELECT 1 FROM public.assessment_access g
                WHERE g.session_id = assessment_sessions.id
                AND g.subject = {SUBJECT} AND g.role = ANY({ROLES})
            )
        )
    """),
    ("assessment_sessions", "assessment_create", "INSERT", f"""
        {WORKER} AND status = 'draft' AND certification_issued = false
        AND EXISTS (
            SELECT 1 FROM public.workers w WHERE w.id = worker_id
            AND w.identity_subject = {SUBJECT}
        )
        AND EXISTS (
            SELECT 1 FROM public.trade_packages t WHERE t.id = trade_package_id
            AND t.status = 'draft_demo_only'
            AND NOT t.approved_for_assessment AND NOT t.certification_enabled
        )
    """),
    ("evidence_records", "evidence_read", "SELECT", """
        EXISTS (
            SELECT 1 FROM public.assessment_sessions s
            WHERE s.id = evidence_records.session_id
        )
    """),
    ("evidence_records", "evidence_create", "INSERT", f"""
        {WORKER} AND status = 'metadata_only' AND storage_key IS NULL
        AND EXISTS (
            SELECT 1 FROM public.assessment_sessions s
            JOIN public.workers w ON w.id = s.worker_id
            WHERE s.id = evidence_records.session_id
            AND s.status IN ('draft','in_progress')
            AND w.identity_subject = {SUBJECT}
        )
    """),
    ("audit_events", "audit_read", "SELECT", f"""
        {STAFF} AND EXISTS (
            SELECT 1 FROM public.assessment_access g
            WHERE g.session_id = audit_events.session_id
            AND g.subject = {SUBJECT} AND g.role = ANY({ROLES})
        )
    """),
    ("audit_events", "audit_append", "INSERT", f"""
        {WORKER} AND actor_reference = {SUBJECT}
        AND (
            (
                session_id IS NULL AND event_type = 'demo_worker_created'
                AND EXISTS (
                    SELECT 1 FROM public.workers w
                    WHERE w.id::text = audit_events.payload->>'worker_id'
                    AND w.identity_subject = {SUBJECT}
                )
            ) OR (
                event_type IN ('demo_assessment_created','evidence_metadata_registered')
                AND EXISTS (
                    SELECT 1 FROM public.assessment_sessions s
                    JOIN public.workers w ON w.id = s.worker_id
                    WHERE s.id = audit_events.session_id
                    AND w.identity_subject = {SUBJECT}
                )
            )
        )
    """),
)


def upgrade():
    # The role starts with NOLOGIN. A separate local provisioning command configures
    # a random password. A name collision intentionally fails instead of reusing a role.
    op.execute(
        "CREATE ROLE yogya_app NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
        "NOINHERIT NOREPLICATION NOBYPASSRLS"
    )
    op.execute("GRANT USAGE ON SCHEMA public TO yogya_app")
    op.execute("GRANT SELECT ON public.trade_packages, public.assessment_access TO yogya_app")
    op.execute(
        "GRANT SELECT, INSERT ON public.workers, public.assessment_sessions, "
        "public.evidence_records, public.audit_events TO yogya_app"
    )
    # No runtime grants on rubric_scores, no assignment mutations, no UPDATE/DELETE.
    for table in TABLES:
        op.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
    for table, name, command, predicate in POLICIES:
        clause = "USING" if command == "SELECT" else "WITH CHECK"
        op.execute(f"CREATE POLICY {name} ON public.{table} FOR {command} "
                   f"TO yogya_app {clause} ({predicate})")


def downgrade():
    for table, name, _, _ in reversed(POLICIES):
        op.execute(f"DROP POLICY {name} ON public.{table}")
    for table in TABLES:
        op.execute(f"ALTER TABLE public.{table} DISABLE ROW LEVEL SECURITY")
    for table in TABLES:
        op.execute(f"REVOKE ALL ON public.{table} FROM yogya_app")
    op.execute("REVOKE USAGE ON SCHEMA public FROM yogya_app")
    op.execute("DROP ROLE yogya_app")
