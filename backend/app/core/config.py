from pydantic_settings import BaseSettings, SettingsConfigDict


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

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
