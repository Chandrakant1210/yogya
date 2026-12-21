from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select, text
from sqlalchemy.exc import DBAPIError

from app.db.session import get_admin_engine, get_engine
from app.main import app
from app.models.domain import (
    AssessmentAccess,
    AssessmentSession,
    AuditEvent,
    EvidenceRecord,
    Worker,
)


def set_identity(conn, subject, roles):
    conn.execute(
        text("SELECT set_config('yogya.subject', :subject, true), "
             "set_config('yogya.roles', :roles, true)"),
        {"subject": subject, "roles": roles},
    )


def test_runtime_identity_and_rls_flags():
    with get_engine().connect() as conn:
        row = conn.execute(text(
            "SELECT current_user, rolsuper, rolbypassrls, rolcreaterole, rolcreatedb, "
            "rolreplication, rolinherit FROM pg_roles WHERE rolname=current_user"
        )).one()
        assert row[0] == "yogya_app"
        assert not any(row[1:])
        policies = conn.execute(text(
            "SELECT count(*) FROM pg_class WHERE relnamespace='public'::regnamespace "
            "AND relrowsecurity AND relname IN ('trade_packages','workers',"
            "'assessment_sessions','assessment_access','evidence_records',"
            "'audit_events','rubric_scores')"
        )).scalar_one()
        assert policies == 7
        assert conn.execute(text("SELECT count(*) FROM public.workers")).scalar_one() == 0
        assert conn.execute(text(
            "SELECT count(*) FROM public.assessment_sessions"
        )).scalar_one() == 0


def cleanup(subjects):
    # Only rows belonging to fresh, randomly generated synthetic test principals.
    with get_admin_engine().begin() as conn:
        ids = list(conn.scalars(
            select(Worker.id).where(Worker.identity_subject.in_(subjects))
        ))
        sessions = select(AssessmentSession.id).where(AssessmentSession.worker_id.in_(ids))
        conn.execute(delete(AuditEvent).where(
            (AuditEvent.session_id.in_(sessions)) | (AuditEvent.actor_reference.in_(subjects))
        ))
        conn.execute(delete(EvidenceRecord).where(EvidenceRecord.session_id.in_(sessions)))
        conn.execute(delete(AssessmentAccess).where(AssessmentAccess.session_id.in_(sessions)))
        conn.execute(delete(AssessmentSession).where(AssessmentSession.worker_id.in_(ids)))
        conn.execute(delete(Worker).where(Worker.id.in_(ids)))


def test_actual_runtime_api_and_database_isolation(token_factory):
    alice, bob, reviewer = (str(uuid4()) for _ in range(3))
    headers_a = token_factory(subject=alice)
    headers_b = token_factory(subject=bob)
    headers_staff = token_factory(reviewer, ("assessor",), "yogya-assessor")
    try:
        with TestClient(app) as client:
            trade = client.get("/api/v1/trades/domestic-electrician", headers=headers_a)
            assert trade.status_code == 200
            worker_a = client.post(
                "/api/v1/workers", headers=headers_a,
                json={"external_reference": f"DEMO-{uuid4()}"},
            )
            assert worker_a.status_code == 201, worker_a.text
            worker_b = client.post(
                "/api/v1/workers", headers=headers_b,
                json={"external_reference": f"DEMO-{uuid4()}"},
            )
            assert worker_b.status_code == 201, worker_b.text
            session = client.post(
                "/api/v1/assessments", headers=headers_a,
                json={"worker_id": worker_a.json()["id"], "trade_package_id": trade.json()["id"]},
            )
            assert session.status_code == 201, session.text
            session_id = UUID(session.json()["id"])
            url = f"/api/v1/assessments/{session_id}"
            evidence = {
                "client_evidence_id": str(uuid4()), "requirement_id": "DEMO-E01",
                "media_type": "image", "sha256": "a" * 64, "size_bytes": 1024,
            }
            first = client.post(url + "/evidence", headers=headers_a, json=evidence)
            assert first.status_code == 200, first.text
            second = client.post(url + "/evidence", headers=headers_a, json=evidence)
            assert second.status_code == 200
            assert first.json()["id"] == second.json()["id"]
            assert client.get(url, headers=headers_b).status_code == 404
            denied = client.post(url + "/evidence", headers=headers_b, json=evidence)
            assert denied.status_code == 404
            assert client.get(url + "/audit", headers=headers_a).status_code == 403
            assert client.get(url, headers=headers_staff).status_code == 404
            with get_admin_engine().begin() as conn:
                conn.execute(AssessmentAccess.__table__.insert().values(
                    session_id=session_id, subject=reviewer, role="assessor",
                ))
            assert client.get(url, headers=headers_staff).status_code == 200
            assert client.get(url + "/evidence", headers=headers_staff).status_code == 200
            audit = client.get(url + "/audit", headers=headers_staff)
            assert audit.status_code == 200
            assert len(audit.json()) == 2

        # Use actual runtime credentials, not application ownership helper.
        with get_engine().connect() as conn:
            set_identity(conn, alice, "worker")
            assert conn.execute(text(
                "SELECT identity_subject FROM public.workers"
            )).scalars().all() == [alice]
            assert conn.execute(text(
                "SELECT count(*) FROM public.audit_events"
            )).scalar_one() == 0
            with pytest.raises(DBAPIError):
                with conn.begin_nested():
                    conn.execute(text(
                        "INSERT INTO public.workers "
                        "(id,external_reference,preferred_language,identity_subject) "
                        "VALUES (:id,:ref,'en',:target)"
                    ), {"id": uuid4(), "ref": f"DEMO-{uuid4()}", "target": str(uuid4())})
            conn.commit()
            # Same pooled connection, new transaction: prior identity must not persist.
            assert conn.execute(text("SELECT count(*) FROM public.workers")).scalar_one() == 0
            set_identity(conn, bob, "worker")
            assert conn.execute(text(
                "SELECT count(*) FROM public.assessment_sessions WHERE id=:id"
            ), {"id": session_id}).scalar_one() == 0
            assert conn.execute(text(
                "SELECT count(*) FROM public.evidence_records WHERE session_id=:id"
            ), {"id": session_id}).scalar_one() == 0
            with pytest.raises(DBAPIError):
                with conn.begin_nested():
                    conn.execute(text(
                        "INSERT INTO public.assessment_access (session_id, subject, role) "
                        "VALUES (:id, :subject, 'assessor')"
                    ), {"id": session_id, "subject": bob})
    finally:
        cleanup([alice, bob, reviewer])
