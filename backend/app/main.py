from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-assisted, evidence-centric skill assessment. "
        "Human-controlled certification. "
        "Development environment only."
    )
)

app.include_router(
    api_router,
    prefix=settings.api_prefix
)


@app.get("/", tags=["Root"])
def root():
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "development",
        "documentation": "/docs",
        "certification_enabled": False
    }
