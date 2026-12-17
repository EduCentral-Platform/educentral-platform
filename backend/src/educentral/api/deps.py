"""Dependencias FastAPI compartidas para DB, sesión, tenancy, CSRF y auditoría."""

from collections.abc import Callable, Generator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from educentral.config import Settings
from educentral.config import settings as default_settings
from educentral.core.errors import AppError
from educentral.core.rate_limit import LoginRateLimiter
from educentral.core.security import constant_time_equals
from educentral.core.tenancy import TenantContext
from educentral.database import get_db_session, set_tenant_context
from educentral.domain.auth import SessionProfile
from educentral.services.audit_service import AuditService
from educentral.services.auth_service import AuthService

CSRF_HEADER_NAME = "X-CSRF-Token"
_SAFE_HTTP_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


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


def get_audit_service(
    db: Annotated[Session, Depends(get_db)],
) -> AuditService:
    """Construye el servicio de auditoría append-only para la solicitud actual."""

    return AuditService(db=db)


def get_current_actor(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> SessionProfile:
    """Resuelve la sesión activa desde la cookie opaca o lanza 401 AUTH_REQUIRED."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    return auth.get_me(session_token=session_token)


def verify_csrf_for_writes(
    request: Request,
    actor: Annotated[SessionProfile, Depends(get_current_actor)],
) -> None:
    """Valida ``X-CSRF-Token`` en todas las solicitudes de escritura."""

    if request.method in _SAFE_HTTP_METHODS:
        return
    provided = request.headers.get(CSRF_HEADER_NAME, "")
    if not provided or not constant_time_equals(provided.encode(), actor.csrf_token.encode()):
        raise AppError(status_code=403, code="CSRF_INVALID", message="La validación CSRF falló.")


def get_tenant_context(
    db: Annotated[Session, Depends(get_db)],
    actor: Annotated[SessionProfile, Depends(get_current_actor)],
    _: Annotated[None, Depends(verify_csrf_for_writes)],
) -> TenantContext:
    """Resuelve el contexto multiinstitución y fija ``app.institution_id`` en PostgreSQL."""

    tenant = TenantContext.from_actor(actor)
    set_tenant_context(db, tenant.institution_id)
    return tenant


def require_permission(
    permission_code: str,
    *,
    allowed_scopes: tuple[str, ...] | None = None,
) -> Callable[..., TenantContext]:
    """Fábrica de dependencia FastAPI que exige permiso y alcance sobre el tenant activo."""

    def _guard(
        tenant: Annotated[TenantContext, Depends(get_tenant_context)],
    ) -> TenantContext:
        tenant.require_permission(permission_code, allowed_scopes=allowed_scopes)
        return tenant

    return _guard


def get_client_ip(request: Request) -> str:
    """Extrae la IP del cliente para el rate limit de inicio de sesión."""

    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    if forwarded:
        return forwarded
    if request.client and request.client.host:
        return request.client.host
    return "unknown"
