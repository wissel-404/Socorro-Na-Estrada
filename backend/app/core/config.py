from typing import Self

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.areas import ALL_AREAS


class Settings(BaseSettings):
    app_name: str = "HAWRAF"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://USER:PASSWORD@HOST/DATABASE?sslmode=require"
    secret_key: str = "change_me_only_for_local_development"
    access_token_minutes: int = 15
    session_days: int = 30  # conta a partir da última renovação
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
    expo_access_token: str = ""  # só se a segurança extra estiver ligada na Expo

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

    @model_validator(mode="after")
    def _own_secret_key(self) -> Self:
        weak = len(self.secret_key) < 32 or self.secret_key.startswith("change_me")
        if self.app_env != "development" and weak:
            raise ValueError("SECRET_KEY: defina uma chave própria com 32 caracteres ou mais.")
        return self


settings = Settings()
