# Yogya Infrastructure

## Phase 02 - Local Development

Docker Compose provisions PostgreSQL 16 with pgvector.

| Component | Configuration |
|---|---|
| Compose project | yogya |
| Database | yogya |
| Host binding | 127.0.0.1:5433 |
| Container port | 5432 |
| Storage | Persistent named volume |
| Network | Dedicated bridge network |

## Start

From repository root:

    docker compose --env-file backend/.env -f infrastructure/compose.yml up -d --wait

## Status

    docker compose --env-file backend/.env -f infrastructure/compose.yml ps

## Stop Without Deleting Data

    docker compose --env-file backend/.env -f infrastructure/compose.yml stop

## Security

Database credentials are generated locally.
Never commit backend/.env.

The database is bound to localhost for development.

The pgvector image tag is not digest-pinned yet.

Production identity management, object storage,
workflow orchestration, monitoring, backups,
least-privilege database roles and RLS remain pending.

Do not delete persistent volumes without reviewing
their contents and backup requirements.
