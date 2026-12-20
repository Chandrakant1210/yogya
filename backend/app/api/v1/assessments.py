from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.domain import AssessmentSession, AuditEvent, EvidenceRecord, TradePackage, Worker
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


def require_session(db, session_id):
    session = db.get(AssessmentSession, session_id)

    if session is None:
        raise HTTPException(404, "Assessment not found")

    return session


@router.post("", response_model=AssessmentRead, status_code=201)
def create_assessment(
    data: AssessmentCreate,
    db: Session = Depends(get_db)
):
    worker = db.get(Worker, data.worker_id)
    package = db.get(TradePackage, data.trade_package_id)

    if worker is None:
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
        session.id
    )

    db.commit()

    return session


@router.get("/{session_id}", response_model=AssessmentRead)
def get_assessment(
    session_id: UUID,
    db: Session = Depends(get_db)
):
    return require_session(db, session_id)


def same_evidence(existing, data):
    return all(
        getattr(existing, key) == value
        for key, value in data.model_dump().items()
    )


@router.post("/{session_id}/evidence", response_model=EvidenceRead)
def register_evidence(
    session_id: UUID,
    data: EvidenceCreate,
    db: Session = Depends(get_db)
):
    session = require_session(db, session_id)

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
            session_id
        )

        db.commit()

    except IntegrityError:
        db.rollback()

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
    db: Session = Depends(get_db)
):
    require_session(db, session_id)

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
    db: Session = Depends(get_db)
):
    require_session(db, session_id)

    return list(
        db.scalars(
            select(AuditEvent).where(
                AuditEvent.session_id == session_id
            ).order_by(AuditEvent.created_at)
        )
    )
