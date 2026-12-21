from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.policy import policy_ready
from app.db.session import get_engine

router = APIRouter(tags=["Health"])


@router.get("/ready")
def readiness():
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))

            vector_version = connection.execute(
                text(
                    "SELECT extversion FROM pg_extension "
                    "WHERE extname = 'vector'"
                )
            ).scalar_one_or_none()

            if vector_version is None:
                return JSONResponse(
                    status_code=503,
                    content={
                        "status": "not_ready",
                        "database": "available",
                        "pgvector": "missing",
                        "certification_enabled": False
                    }
                )

        if not policy_ready():
            return JSONResponse(
                status_code=503,
                content={
                    "status": "not_ready",
                    "database": "available",
                    "policy": "unavailable",
                    "certification_enabled": False,
                },
            )

        return {
            "status": "ready",
            "policy": "available",
            "database": "available",
            "pgvector": vector_version,
            "certification_enabled": False
        }

    except (SQLAlchemyError, RuntimeError):
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "database": "unavailable",
                "certification_enabled": False
            }
        )
