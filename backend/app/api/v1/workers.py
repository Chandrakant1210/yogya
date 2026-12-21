from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import Identity
from app.core.policy import require_action
from app.db.session import get_db
from app.models.domain import Worker
from app.schemas.domain import WorkerCreate, WorkerRead
from app.services.audit_service import record_event

router = APIRouter(prefix="/workers", tags=["Workers"])


@router.post("", response_model=WorkerRead, status_code=201)
def create_worker(
    data: WorkerCreate,
    identity: Identity = Depends(require_action("worker.create", "worker")),
    db: Session = Depends(get_db)
):
    existing = db.scalar(
        select(Worker).where(
            (Worker.external_reference == data.external_reference)
            | (Worker.identity_subject == identity.subject)
        )
    )

    if existing is not None:
        raise HTTPException(409, "Worker profile or reference already exists")

    worker = Worker(**data.model_dump(), identity_subject=identity.subject)

    db.add(worker)

    try:
        db.flush()

        record_event(
            db,
            "demo_worker_created",
            {"worker_id": str(worker.id)},
            actor_reference=identity.subject
        )

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Worker reference conflict"
        ) from None

    return worker


@router.get("/me", response_model=WorkerRead)
def my_worker(
    identity: Identity = Depends(require_action("worker.read", "worker")),
    db: Session = Depends(get_db),
):
    worker = db.scalar(select(Worker).where(Worker.identity_subject == identity.subject))
    if worker is None:
        raise HTTPException(404, "Worker not found")
    return worker


@router.get("/{worker_id}", response_model=WorkerRead)
def get_worker(
    worker_id: UUID,
    identity: Identity = Depends(require_action("worker.read", "worker")),
    db: Session = Depends(get_db)
):
    worker = db.get(Worker, worker_id)

    if worker is None or worker.identity_subject != identity.subject:
        raise HTTPException(404, "Worker not found")

    return worker
