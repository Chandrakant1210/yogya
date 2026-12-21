from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
REPOSITORY_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = "Yogya API"
    app_version: str = "0.1.0"
    environment: str = "development"
    api_prefix: str = "/api/v1"

    database_url: str | None = Field(
        default=None,
        repr=False
    )

    runtime_database_url: str | None = Field(default=None, repr=False)

    certification_enabled: bool = False

    oidc_issuer: str = "http://localhost:8081/realms/yogya"
    oidc_audience: str = "yogya-api"

    opa_url: str = "http://127.0.0.1:8181"
    opa_token: str | None = Field(default=None, repr=False)

    trade_packages_dir: Path = (
        REPOSITORY_ROOT / "trade-packages"
    )

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_prefix="YOGYA_",
        extra="ignore"
    )


settings = Settings()

if settings.certification_enabled:
    raise RuntimeError(
        "Official certification is disabled in this development phase."
    )
