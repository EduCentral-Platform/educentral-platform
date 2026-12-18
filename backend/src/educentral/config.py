"""Configuración leída del entorno. No contiene secretos reales."""

from pydantic_settings import BaseSettings, SettingsConfigDict

_LOCAL_DEV_FALLBACK_SECRET = "educentral-local-dev-only-change-in-production"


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
    session_ttl_seconds: int = 28_800
    cookie_secure: bool | None = None
    login_rate_limit_max_attempts: int = 5
    login_rate_limit_window_seconds: int = 300
    allowed_origins: str = "http://localhost:5173"
    max_upload_bytes: int = 2_097_152
    logo_storage_dir: str = "storage/logos"
    ai_provider: str = "openrouter"
    ai_api_key: str | None = None
    ai_model: str | None = None

    @property
    def effective_cookie_secure(self) -> bool:
        """Determina si las cookies llevan atributo Secure y prefijo __Host-."""

        if self.cookie_secure is not None:
            return self.cookie_secure
        return self.app_env.lower() not in {"local", "test"}

    @property
    def session_cookie_name(self) -> str:
        """Nombre de la cookie de sesión opaca."""

        return "__Host-session" if self.effective_cookie_secure else "educentral_session"

    @property
    def preauth_cookie_name(self) -> str:
        """Nombre de la cookie CSRF previa a la autenticación."""

        return "__Host-preauth" if self.effective_cookie_secure else "educentral_preauth"

    @property
    def effective_session_secret(self) -> str:
        """Devuelve el secreto para derivación CSRF; obligatorio fuera de local/test."""

        if self.session_secret:
            return self.session_secret
        if self.app_env.lower() in {"local", "test"}:
            return _LOCAL_DEV_FALLBACK_SECRET
        raise RuntimeError("SESSION_SECRET debe configurarse fuera de ambientes locales.")


settings = Settings()
