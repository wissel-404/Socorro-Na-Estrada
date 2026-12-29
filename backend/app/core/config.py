from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.areas import ALL_AREAS


class Settings(BaseSettings):
    app_name: str = "HAWRAF"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://USER:PASSWORD@HOST/DATABASE?sslmode=require"
    secret_key: str = "change_me"
    cors_origins: list[str] = [
        "http://localhost:8081",
        "http://localhost:19006",
        "exp://localhost:8081",
    ]
    log_level: str = "INFO"
    # Módulos e perfis activos. Nomes em app/core/areas.py.
    enabled_areas: list[str] = list(ALL_AREAS)
    scheduler_enabled: bool = True
    upload_dir: str = "uploads"
    max_upload_mb: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @field_validator("enabled_areas")
    @classmethod
    def _known_areas(cls, value: list[str]) -> list[str]:
        unknown = sorted(set(value) - set(ALL_AREAS))
        if unknown:
            raise ValueError(f"Áreas desconhecidas: {', '.join(unknown)}")
        return value


settings = Settings()
