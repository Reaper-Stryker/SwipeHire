from functools import lru_cache
from typing import List
import warnings

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_DEV_JWT_FALLBACK = "dev-only-insecure-secret-do-not-use-in-production"
_LOCAL_ENVS = {"development", "testing", "local"}


class Settings(BaseSettings):
    """Application settings loaded from environment variables / backend/.env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "SwipeHire API"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    # Comma-separated string in .env -> parsed via cors_origins_list property
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Optional at startup so developers can boot FastAPI before configuring PostgreSQL/Supabase
    database_url: str = ""

    # JWT configuration (must be overridden with a strong secret in production)
    jwt_secret_key: str = _DEV_JWT_FALLBACK
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    upload_dir: str = "uploads"
    max_resume_size_mb: int = 5

    @property
    def max_resume_size_bytes(self) -> int:
        return self.max_resume_size_mb * 1024 * 1024

    @model_validator(mode="after")
    def validate_jwt_secret(self) -> "Settings":
        env = self.app_env.strip().lower()
        secret = self.jwt_secret_key.strip()
        is_insecure = not secret or secret == _DEV_JWT_FALLBACK or secret == "change-me-in-local-env"

        if is_insecure:
            if env not in _LOCAL_ENVS:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a strong secret when "
                    f"APP_ENV={self.app_env!r}. Generate one with: "
                    'python -c "import secrets; print(secrets.token_urlsafe(32))"'
                )
            if env == "development":
                warnings.warn(
                    "Using insecure development-only JWT_SECRET_KEY fallback. "
                    "Set a strong JWT_SECRET_KEY in backend/.env before deploying.",
                    UserWarning,
                    stacklevel=2,
                )
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def is_database_configured(self) -> bool:
        return bool(self.database_url and self.database_url.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
