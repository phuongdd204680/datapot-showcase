"""Typed application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"
_BACKEND_ENV = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """Application runtime settings. All sensitive values must come from env vars."""

    model_config = SettingsConfigDict(
        env_file=(str(_ROOT_ENV), str(_BACKEND_ENV)),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="Datapot Showcase API")
    app_version: str = Field(default="0.1.0")
    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Database connection string (provided via DATABASE_URL environment variable)
    database_url: str | None = Field(default=None, alias="DATABASE_URL")

    # Auth & storage configuration
    demo_auth_enabled: bool = Field(default=True, alias="DEMO_AUTH_ENABLED")
    storage_dir: str = Field(default="./storage", alias="STORAGE_DIR")
    max_upload_size_mb: int = Field(default=5, alias="MAX_UPLOAD_SIZE_MB", ge=1, le=20)

    # Comma-separated list of allowed CORS origins
    cors_origins: str = Field(default="http://localhost:3000", alias="CORS_ORIGINS")

    @model_validator(mode="after")
    def validate_production_auth_guard(self) -> "Settings":
        """Enforce kill-switch: demo persona auth is strictly forbidden in production."""
        if self.app_env.strip().lower() == "production" and self.demo_auth_enabled:
            raise ValueError(
                "DEMO_AUTH_ENABLED cannot be true when APP_ENV is set to 'production'."
            )
        return self

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS_ORIGINS into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
