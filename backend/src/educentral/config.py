"""Configuración leída del entorno. No contiene secretos reales."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Variables de entorno de la aplicación."""

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "local"
    database_url: str = "postgresql+psycopg://educentral:educentral@localhost:5432/educentral"
    session_secret: str | None = None
    allowed_origins: str = "http://localhost:5173"
    max_upload_bytes: int = 2_097_152
    ai_provider: str = "openrouter"
    ai_api_key: str | None = None
    ai_model: str | None = None


settings = Settings()
