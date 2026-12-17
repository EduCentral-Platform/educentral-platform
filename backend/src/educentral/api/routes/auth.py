"""Router HTTP del módulo de autenticación (/api/v1/auth/*)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from educentral.api.deps import (
    CSRF_HEADER_NAME,
    get_app_settings,
    get_audit_service,
    get_auth_service,
    get_client_ip,
)
from educentral.api.schemas.auth import (
    CsrfTokenResponse,
    ErrorResponse,
    LoginRequest,
    MeResponse,
    SwitchInstitutionRequest,
)
from educentral.config import Settings
from educentral.core.errors import AppError
from educentral.services.audit_service import AuditService
from educentral.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def _set_cookie(
    response: Response,
    *,
    name: str,
    value: str,
    max_age: int,
    secure: bool,
) -> None:
    response.set_cookie(
        key=name,
        value=value,
        max_age=max_age,
        httponly=True,
        secure=secure,
        samesite="lax",
        path="/",
    )


def _clear_cookie(response: Response, *, name: str, secure: bool) -> None:
    response.delete_cookie(
        key=name,
        httponly=True,
        secure=secure,
        samesite="lax",
        path="/",
    )


@router.get(
    "/csrf",
    response_model=CsrfTokenResponse,
    summary="Obtener token CSRF",
    responses={
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def get_csrf(
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> CsrfTokenResponse:
    """Entrega el token CSRF y emite la cookie pre-auth cuando no existe sesión activa."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    issued = service.issue_csrf(session_token=session_token)
    if issued.preauth_cookie is not None:
        _set_cookie(
            response,
            name=app_settings.preauth_cookie_name,
            value=issued.preauth_cookie,
            max_age=app_settings.session_ttl_seconds,
            secure=app_settings.effective_cookie_secure,
        )
    return CsrfTokenResponse(csrf_token=issued.csrf_token)


@router.post(
    "/login",
    response_model=MeResponse,
    summary="Iniciar sesión",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
    audit: Annotated[AuditService, Depends(get_audit_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
    client_ip: Annotated[str, Depends(get_client_ip)],
) -> MeResponse:
    """Autentica credenciales con Argon2id y crea una sesión opaca en servidor."""

    try:
        issued = service.login(
            email=str(payload.email),
            password=payload.password,
            csrf_header=request.headers.get(CSRF_HEADER_NAME),
            preauth_cookie=request.cookies.get(app_settings.preauth_cookie_name),
            client_ip=client_ip,
        )
    except AppError as exc:
        audit.record(
            action="auth.login",
            entity_type="auth_session",
            result="denied",
            metadata={"reason": exc.code},
        )
        raise

    audit.record(
        action="auth.login",
        entity_type="auth_session",
        result="success",
        institution_id=issued.profile.active_institution_id,
        actor_user_id=issued.profile.user_id,
    )
    _clear_cookie(
        response,
        name=app_settings.preauth_cookie_name,
        secure=app_settings.effective_cookie_secure,
    )
    _set_cookie(
        response,
        name=app_settings.session_cookie_name,
        value=issued.session_token,
        max_age=app_settings.session_ttl_seconds,
        secure=app_settings.effective_cookie_secure,
    )
    return MeResponse.from_domain(issued.profile)


@router.get(
    "/me",
    response_model=MeResponse,
    summary="Consultar sesión y membresías",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def get_me(
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> MeResponse:
    """Devuelve perfil, institución activa, membresías y permisos efectivos."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    profile = service.get_me(session_token=session_token)
    return MeResponse.from_domain(profile)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revocar sesión",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def logout(
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
    audit: Annotated[AuditService, Depends(get_audit_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> Response:
    """Revoca la sesión opaca en servidor y expira la cookie en el navegador."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    actor = service.get_me(session_token=session_token)
    service.logout(
        session_token=session_token,
        csrf_header=request.headers.get(CSRF_HEADER_NAME),
    )
    audit.record(
        action="auth.logout",
        entity_type="auth_session",
        result="success",
        institution_id=actor.active_institution_id,
        actor_user_id=actor.user_id,
    )
    _clear_cookie(
        response,
        name=app_settings.session_cookie_name,
        secure=app_settings.effective_cookie_secure,
    )
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post(
    "/switch-institution",
    response_model=MeResponse,
    summary="Cambiar institución activa",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def switch_institution(
    payload: SwitchInstitutionRequest,
    request: Request,
    response: Response,
    service: Annotated[AuthService, Depends(get_auth_service)],
    audit: Annotated[AuditService, Depends(get_audit_service)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> MeResponse:
    """Cambia el contexto institucional rotando la cookie de sesión y el token CSRF."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    actor = service.get_me(session_token=session_token)
    try:
        issued = service.switch_institution(
            session_token=session_token,
            csrf_header=request.headers.get(CSRF_HEADER_NAME),
            institution_id=payload.institution_id,
        )
    except AppError as exc:
        audit.record(
            action="auth.switch_institution",
            entity_type="institution",
            entity_id=payload.institution_id,
            result="denied",
            institution_id=actor.active_institution_id,
            actor_user_id=actor.user_id,
            metadata={"reason": exc.code},
        )
        raise

    audit.record(
        action="auth.switch_institution",
        entity_type="institution",
        entity_id=payload.institution_id,
        result="success",
        institution_id=issued.profile.active_institution_id,
        actor_user_id=issued.profile.user_id,
        metadata={
            "from_institution_id": actor.active_institution_id,
            "to_institution_id": payload.institution_id,
        },
    )
    _set_cookie(
        response,
        name=app_settings.session_cookie_name,
        value=issued.session_token,
        max_age=app_settings.session_ttl_seconds,
        secure=app_settings.effective_cookie_secure,
    )
    return MeResponse.from_domain(issued.profile)
