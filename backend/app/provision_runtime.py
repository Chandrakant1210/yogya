"""Provision the restricted login locally. Never print credentials."""

import secrets

from dotenv import dotenv_values
from psycopg import sql
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.config import BACKEND_DIR, settings
from app.db.session import get_admin_engine

ENV_KEY = "YOGYA_RUNTIME_DATABASE_URL"
ROLE = "yogya_app"


def main():
    path = BACKEND_DIR / ".env"
    if not path.is_file() or not settings.database_url:
        raise SystemExit("Local .env and operator database URL are required.")
    owner_url = make_url(settings.database_url)
    env_values = dotenv_values(path)
    configured = env_values.get(ENV_KEY)
    with get_admin_engine().connect() as conn:
        row = conn.execute(text(
            "SELECT rolcanlogin, rolsuper, rolbypassrls, rolcreaterole, rolcreatedb, "
            "rolreplication, rolinherit, "
            "EXISTS (SELECT 1 FROM pg_auth_members WHERE member = r.oid) AS member_of, "
            "EXISTS (SELECT 1 FROM pg_class WHERE relowner = r.oid "
            "AND relnamespace = 'public'::regnamespace) AS owns_tables "
            "FROM pg_roles r WHERE rolname = 'yogya_app'"
        )).mappings().one_or_none()
    if row is None:
        raise SystemExit("Runtime role missing. Apply the RLS migration first.")
    if any(row[k] for k in (
        "rolsuper", "rolbypassrls", "rolcreaterole", "rolcreatedb",
        "rolreplication", "rolinherit", "member_of", "owns_tables",
    )):
        raise SystemExit("Runtime role has unexpected privileges. Stop and review.")
    if configured:
        runtime_url = make_url(configured)
        if (
            runtime_url.username != ROLE
            or runtime_url.host != owner_url.host
            or runtime_url.port != owner_url.port
            or runtime_url.database != owner_url.database
            or runtime_url.drivername != owner_url.drivername
            or not runtime_url.password
        ):
            raise SystemExit("Configured runtime URL does not match the local Yogya database.")
    else:
        if ENV_KEY in env_values or row["rolcanlogin"]:
            raise SystemExit("Runtime credential state is ambiguous; no password reset performed.")
        runtime_url = owner_url.set(username=ROLE, password=secrets.token_hex(32))
        # Set the local secret before enabling login, so a failed activation is retryable.
        content = path.read_text(encoding="utf-8")
        new_line = runtime_url.render_as_string(hide_password=False)
        temporary = path.with_name(".env.runtime.tmp")
        if temporary.exists():
            raise SystemExit("Temporary credential file already exists; inspect privately.")
        temporary.write_text(
            content.rstrip() + f"\n{ENV_KEY}={new_line}\n", encoding="utf-8", newline="\n"
        )
        temporary.replace(path)
    if not row["rolcanlogin"]:
        raw = get_admin_engine().raw_connection()
        try:
            with raw.cursor() as cur:
                cur.execute(sql.SQL("ALTER ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(ROLE), sql.Literal(runtime_url.password)
                ))
            raw.commit()
        except Exception:
            raw.rollback()
            raise SystemExit("Could not activate restricted login; check local database.") from None
        finally:
            raw.close()
    runtime = create_engine(runtime_url, hide_parameters=True, connect_args={"connect_timeout": 5})
    try:
        with runtime.connect() as connection:
            assert connection.execute(text("SELECT current_user")).scalar_one() == ROLE
            assert connection.execute(text("SELECT count(*) FROM public.workers")).scalar_one() == 0
        print("PASS: Restricted runtime login")
        print("PASS: No worker rows are visible without identity")
    except Exception:
        raise SystemExit("Restricted login verification failed. No credentials printed.") from None
    finally:
        runtime.dispose()


if __name__ == "__main__":
    main()
