from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.domain import Worker
from app.schemas.domain import WorkerCreate, WorkerRead
from app.services.audit_service import record_event

router = APIRouter(prefix="/workers", tags=["Workers"])


@router.post("", response_model=WorkerRead, status_code=201)
def create_worker(
    data: WorkerCreate,
    db: Session = Depends(get_db)
):
    existing = db.scalar(
        select(Worker).where(
            Worker.external_reference == data.external_reference
        )
    )

    if existing is not None:
        raise HTTPException(409, "Worker reference already exists")

    worker = Worker(**data.model_dump())

    db.add(worker)

    try:
        db.flush()

        record_event(
            db,
            "demo_worker_created",
            {"worker_id": str(worker.id)}
        )

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409, "Worker reference conflict"
        ) from None

    return worker


@router.get("/{worker_id}", response_model=WorkerRead)
def get_worker(
    worker_id: UUID,
    db: Session = Depends(get_db)
):
    worker = db.get(Worker, worker_id)

    if worker is None:
        raise HTTPException(404, "Worker not found")

    return worker
