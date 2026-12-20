from app.models.domain import AuditEvent


def record_event(db, event_type, payload, session_id=None):
    event = AuditEvent(
        session_id=session_id,
        event_type=event_type,
        actor_reference="unauthenticated_demo",
        payload=payload
    )

    db.add(event)

    return event
