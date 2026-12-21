from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import AUDIT_ROLES, READ_ROLES, Identity
from app.core.policy import require_action
from app.db.session import get_db
from app.models.domain import (
    AssessmentAccess,
    AssessmentSession,
    AuditEvent,
    EvidenceRecord,
    TradePackage,
    Worker,
)
from app.schemas.domain import (
    AssessmentCreate,
    AssessmentRead,
    AuditRead,
    EvidenceCreate,
    EvidenceRead,
)
from app.services.audit_service import record_event

router = APIRouter(
    prefix="/assessments",
    tags=["Demo Assessments"]
)


def require_session(db, session_id, identity: Identity, *, owner_only=False, audit_only=False):
    session = db.get(AssessmentSession, session_id)
    if session is None:
        raise HTTPException(404, "Assessment not found")

    if not audit_only and "worker" in identity.roles:
        worker = db.get(Worker, session.worker_id)
        if worker is not None and worker.identity_subject == identity.subject:
            return session

    if not owner_only:
        grant_roles = identity.roles & AUDIT_ROLES
        if grant_roles:
            grant = db.scalar(
                select(AssessmentAccess).where(
                    AssessmentAccess.session_id == session_id,
                    AssessmentAccess.subject == identity.subject,
                    AssessmentAccess.role.in_(grant_roles),
                )
            )
            if grant is not None:
                return session

    raise HTTPException(404, "Assessment not found")


@router.post("", response_model=AssessmentRead, status_code=201)
def create_assessment(
    data: AssessmentCreate,
    identity: Identity = Depends(require_action("assessment.create", "worker")),
    db: Session = Depends(get_db)
):
    worker = db.get(Worker, data.worker_id)
    package = db.get(TradePackage, data.trade_package_id)

    if worker is None or worker.identity_subject != identity.subject:
        raise HTTPException(404, "Worker not found")

    if package is None:
        raise HTTPException(404, "Trade package not found")

    if (
        package.status != "draft_demo_only"
        or package.approved_for_assessment
        or package.certification_enabled
    ):
        raise HTTPException(403, "Only draft demo packages allowed")

    session = AssessmentSession(
        **data.model_dump(),
        status="draft",
        certification_issued=False
    )

    db.add(session)
    db.flush()

    record_event(
        db,
        "demo_assessment_created",
        {"trade_package_id": str(package.id)},
        session.id,
        actor_reference=identity.subject
    )

    db.commit()

    return session


@router.get("/{session_id}", response_model=AssessmentRead)
def get_assessment(
    session_id: UUID,
    identity: Identity = Depends(require_action("assessment.read", *READ_ROLES)),
    db: Session = Depends(get_db)
):
    return require_session(db, session_id, identity)


def same_evidence(existing, data):
    return all(
        getattr(existing, key) == value
        for key, value in data.model_dump().items()
    )


@router.post("/{session_id}/evidence", response_model=EvidenceRead)
def register_evidence(
    session_id: UUID,
    data: EvidenceCreate,
    identity: Identity = Depends(require_action("evidence.create", "worker")),
    db: Session = Depends(get_db)
):
    session = require_session(db, session_id, identity, owner_only=True)

    query = select(EvidenceRecord).where(
        EvidenceRecord.session_id == session_id,
        EvidenceRecord.client_evidence_id == data.client_evidence_id
    )

    existing = db.scalar(query)

    if existing is not None:
        if not same_evidence(existing, data):
            raise HTTPException(409, "Evidence identifier conflict")

        return existing

    if session.status not in {"draft", "in_progress"}:
        raise HTTPException(409, "Session does not accept evidence")

    package = db.get(TradePackage, session.trade_package_id)

    if package is None:
        raise HTTPException(409, "Trade configuration unavailable")

    requirements = package.configuration["evidence"]["requirements"]

    requirement = next(
        (
            item for item in requirements
            if item["id"] == data.requirement_id
        ),
        None
    )

    if requirement is None:
        raise HTTPException(422, "Unknown evidence requirement")

    if data.media_type not in requirement["accepted_types"]:
        raise HTTPException(422, "Evidence type not accepted")

    evidence = EvidenceRecord(
        session_id=session_id,
        **data.model_dump(),
        status="metadata_only"
    )

    db.add(evidence)

    try:
        db.flush()

        record_event(
            db,
            "evidence_metadata_registered",
            {
                "evidence_id": str(evidence.id),
                "file_verified": False
            },
            session_id,
            actor_reference=identity.subject
        )

        db.commit()

    except IntegrityError:
        db.rollback()
        require_session(db, session_id, identity, owner_only=True)

        existing = db.scalar(query)

        if existing is not None and same_evidence(existing, data):
            return existing

        raise HTTPException(
            409, "Evidence registration conflict"
        ) from None

    return evidence


@router.get(
    "/{session_id}/evidence",
    response_model=list[EvidenceRead]
)
def list_evidence(
    session_id: UUID,
    identity: Identity = Depends(require_action("evidence.read", *READ_ROLES)),
    db: Session = Depends(get_db)
):
    require_session(db, session_id, identity)

    return list(
        db.scalars(
            select(EvidenceRecord).where(
                EvidenceRecord.session_id == session_id
            ).order_by(EvidenceRecord.created_at)
        )
    )


@router.get(
    "/{session_id}/audit",
    response_model=list[AuditRead]
)
def list_audit(
    session_id: UUID,
    identity: Identity = Depends(require_action("audit.read", *AUDIT_ROLES)),
    db: Session = Depends(get_db)
):
    require_session(db, session_id, identity, audit_only=True)

    return list(
        db.scalars(
            select(AuditEvent).where(
                AuditEvent.session_id == session_id
            ).order_by(AuditEvent.created_at)
        )
    )
