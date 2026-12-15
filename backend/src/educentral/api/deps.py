"""Dependencias FastAPI compartidas para DB, configuración, servicio y cabeceras."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from educentral.config import Settings
from educentral.config import settings as default_settings
from educentral.core.rate_limit import LoginRateLimiter
from educentral.database import get_db_session
from educentral.services.auth_service import AuthService

CSRF_HEADER_NAME = "X-CSRF-Token"


def get_db() -> Generator[Session, None, None]:
    """Inyecta una sesión SQLAlchemy por solicitud."""

    yield from get_db_session()


def get_app_settings(request: Request) -> Settings:
    """Devuelve la configuración activa de la aplicación."""

    configured = getattr(request.app.state, "settings", None)
    if isinstance(configured, Settings):
        return configured
    return default_settings


def get_login_rate_limiter(request: Request) -> LoginRateLimiter:
    """Devuelve el limitador de intentos de login asociado a la app."""

    limiter = getattr(request.app.state, "login_rate_limiter", None)
    if isinstance(limiter, LoginRateLimiter):
        return limiter
    app_settings = get_app_settings(request)
    limiter = LoginRateLimiter(
        max_attempts=app_settings.login_rate_limit_max_attempts,
        window_seconds=app_settings.login_rate_limit_window_seconds,
    )
    request.app.state.login_rate_limiter = limiter
    return limiter


def get_auth_service(
    db: Annotated[Session, Depends(get_db)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
    rate_limiter: Annotated[LoginRateLimiter, Depends(get_login_rate_limiter)],
) -> AuthService:
    """Construye el servicio de autenticación para la solicitud actual."""

    return AuthService(db=db, settings=app_settings, rate_limiter=rate_limiter)


def get_client_ip(request: Request) -> str:
    """Extrae la IP del cliente para el rate limit de inicio de sesión."""

    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    if forwarded:
        return forwarded
    if request.client and request.client.host:
        return request.client.host
    return "unknown"
