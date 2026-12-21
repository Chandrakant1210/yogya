from uuid import uuid4

from sqlalchemy import insert

from app.models.domain import AuditEvent


def record_event(db, event_type, payload, session_id=None, *, actor_reference: str):
    # No INSERT RETURNING: workers may append their own events, not read audit history.
    # This write shares the caller's transaction and rolls back with its domain mutation.
    db.execute(
        insert(AuditEvent.__table__).inline().values(
            id=uuid4(),
            session_id=session_id,
            event_type=event_type,
            actor_reference=actor_reference,
            payload=payload,
        )
    )
