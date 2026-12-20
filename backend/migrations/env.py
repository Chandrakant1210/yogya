from alembic import context
from sqlalchemy import pool, create_engine

from app.core.config import settings
from app.db.base import Base
from app.models import domain  # noqa: F401


target_metadata = Base.metadata


def run_migrations_offline():
    if not settings.database_url:
        raise RuntimeError("Database URL missing")

    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"}
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    if not settings.database_url:
        raise RuntimeError("Database URL missing")

    engine = create_engine(
        settings.database_url,
        poolclass=pool.NullPool
    )

    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
