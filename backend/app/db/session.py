from functools import lru_cache

from fastapi import Depends
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.auth import Identity, get_current_identity
from app.core.config import settings


def make_engine(url):
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_timeout=5,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )


@lru_cache
def get_admin_engine():
    # Explicit operator/test path only. API routes never use this engine.
    if not settings.database_url:
        raise RuntimeError("Operator database URL is not configured")
    return make_engine(settings.database_url)


@lru_cache
def get_engine():
    if not settings.runtime_database_url:
        raise RuntimeError("Runtime database URL is not configured")
    if make_url(settings.runtime_database_url).username != "yogya_app":
        raise RuntimeError("Runtime database must use yogya_app")
    return make_engine(settings.runtime_database_url)


class IdentitySession(Session):
    """Runtime DB session with a verified identity scoped to each transaction."""


@event.listens_for(IdentitySession, "after_begin")
def apply_identity(session, transaction, connection):
    identity = session.info["identity"]
    connection.execute(
        text(
            "SELECT set_config('yogya.subject', :subject, true), "
            "set_config('yogya.roles', :roles, true)"
        ),
        {"subject": identity.subject, "roles": ",".join(sorted(identity.roles))},
    )


def get_db(identity: Identity = Depends(get_current_identity)):
    with IdentitySession(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,
        info={"identity": identity},
    ) as session:
        yield session
