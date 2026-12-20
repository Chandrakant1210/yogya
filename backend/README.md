# Yogya Backend

## Status

Phase 02 - Local development backend foundation.

Yogya is an AI-assisted, evidence-centric RPL assessment platform
with human-controlled certification.

This backend is for synthetic demonstration data only.
Official assessment and certification remain disabled.

## Technology Stack

- Python 3.11
- FastAPI
- Pydantic v2
- SQLAlchemy 2
- Alembic
- PostgreSQL 16
- pgvector
- Docker Compose
- Pytest
- Ruff

## Architecture

    app/
        api/v1/
        core/
        db/
        models/
        repositories/
        schemas/
        services/
        main.py
        seed.py
    migrations/
    tests/

## Database Tables

- trade_packages
- workers
- assessment_sessions
- evidence_records
- rubric_scores
- audit_events

## Local Setup

From the repository root:

    python -m venv backend/.venv
    backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
    backend/.venv/Scripts/python.exe -m pip install -r backend/requirements-dev.txt

Copy backend/.env.example to backend/.env.

Replace the database password placeholders with the same
strong local password in both database settings.

Start PostgreSQL:

    docker compose --env-file backend/.env -f infrastructure/compose.yml up -d --wait

From the backend directory:

    .venv/Scripts/python.exe -m alembic upgrade head
    .venv/Scripts/python.exe -m app.seed
    .venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001

## API Documentation

Swagger UI: http://127.0.0.1:8001/docs

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /api/v1/health |
| GET | /api/v1/ready |
| GET | /api/v1/trades |
| GET | /api/v1/trades/{trade_id} |
| POST | /api/v1/workers |
| GET | /api/v1/workers/{worker_id} |
| POST | /api/v1/assessments |
| GET | /api/v1/assessments/{session_id} |
| POST | /api/v1/assessments/{session_id}/evidence |
| GET | /api/v1/assessments/{session_id}/evidence |
| GET | /api/v1/assessments/{session_id}/audit |

## Testing

Run from backend after migration and trade seeding:

    .venv/Scripts/python.exe -m pytest -v
    .venv/Scripts/python.exe -m ruff check app tests
    .venv/Scripts/python.exe -m alembic check
    .venv/Scripts/python.exe -m pip check

Database integration tests use transactions and rollback.

## Implemented

- Modular FastAPI backend foundation
- PostgreSQL and pgvector connectivity
- Versioned database migrations
- Validated draft trade package import
- Repeatable trade package seeding
- Demo worker and assessment APIs
- Evidence metadata registration
- Evidence request replay protection
- Initial persistent audit events
- Database readiness checks

## Security and Limitations

- No production authentication or authorization.
- No row-level security yet.
- Use synthetic demo data only.
- Do not expose the API publicly.
- Evidence hashes are client-declared metadata.
- No actual evidence upload or file verification.
- Audit events are not yet hash-chained or immutable.
- Rubric score storage exists but scoring APIs are pending.
- Blind-first scoring and safety enforcement remain pending.
- Official certification is disabled.
- Current qualification and authority approval remain pending.
- Offline synchronization is not yet implemented.
- TestClient dependency deprecation warning remains under review.
