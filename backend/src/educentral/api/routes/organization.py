"""Router HTTP de configuración institucional, logo, sedes y jornadas (EDU-15)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Path, Query, Request, Response, UploadFile
from sqlalchemy.orm import Session

from educentral.api.deps import CSRF_HEADER_NAME, get_app_settings, get_auth_service, get_db
from educentral.api.schemas.auth import ErrorResponse
from educentral.api.schemas.organization import (
    CampusCreateRequest,
    CampusListResponse,
    CampusPatchRequest,
    CampusResponse,
    CatalogStatus,
    InstitutionPatchRequest,
    InstitutionResponse,
    ShiftCreateRequest,
    ShiftListResponse,
    ShiftPatchRequest,
    ShiftResponse,
)
from educentral.config import Settings
from educentral.core.errors import AppError
from educentral.core.logo_storage import LocalLogoStorage
from educentral.core.security import constant_time_equals
from educentral.services.auth_service import AuthService
from educentral.services.organization_service import OrganizationService

router = APIRouter()

_ERROR_RESPONSES = {
    401: {"model": ErrorResponse},
    403: {"model": ErrorResponse},
    404: {"model": ErrorResponse},
    409: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
    500: {"model": ErrorResponse},
}


def get_organization_service(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    db: Annotated[Session, Depends(get_db)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> OrganizationService:
    """Resuelve sesión activa, valida CSRF en escrituras y construye el servicio."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    actor = auth.get_me(session_token=session_token)
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        csrf = request.headers.get(CSRF_HEADER_NAME, "")
        if not csrf or not constant_time_equals(csrf.encode(), actor.csrf_token.encode()):
            raise AppError(
                status_code=403,
                code="CSRF_INVALID",
                message="La validación CSRF falló.",
            )

    storage = LocalLogoStorage(app_settings.logo_storage_dir)
    return OrganizationService(
        db=db,
        actor=actor,
        logo_storage=storage,
        max_upload_bytes=app_settings.max_upload_bytes,
    )


OrgService = Annotated[OrganizationService, Depends(get_organization_service)]


@router.get(
    "/institution",
    tags=["institution"],
    response_model=InstitutionResponse,
    summary="Consultar institución activa",
    responses=_ERROR_RESPONSES,
)
def get_institution(service: OrgService) -> InstitutionResponse:
    return service.get_institution()


@router.patch(
    "/institution",
    tags=["institution"],
    response_model=InstitutionResponse,
    summary="Actualizar institución activa",
    responses=_ERROR_RESPONSES,
)
def update_institution(
    payload: InstitutionPatchRequest,
    service: OrgService,
) -> InstitutionResponse:
    return service.update_institution(payload)


@router.post(
    "/institution/logo",
    tags=["institution"],
    response_model=InstitutionResponse,
    summary="Actualizar logo institucional",
    description="PNG o JPEG de hasta 2 MiB, validado y recodificado en servidor.",
    responses=_ERROR_RESPONSES,
)
async def upload_institution_logo(
    service: OrgService,
    app_settings: Annotated[Settings, Depends(get_app_settings)],
    file: Annotated[UploadFile, File()],
    expected_version: Annotated[int, Form(ge=1)],
) -> InstitutionResponse:
    # Lee como máximo max_upload_bytes + 1 para rechazar archivos enormes sin agotar RAM.
    raw = await file.read(app_settings.max_upload_bytes + 1)
    return service.upload_logo(raw_bytes=raw, expected_version=expected_version)


@router.get(
    "/institution/logo",
    tags=["institution"],
    summary="Descargar logo institucional autenticado",
    responses=_ERROR_RESPONSES,
)
def get_institution_logo(service: OrgService) -> Response:
    content, content_type = service.get_logo()
    return Response(
        content=content,
        media_type=content_type,
        headers={"Cache-Control": "private, no-store"},
    )


@router.get(
    "/campuses",
    tags=["campuses"],
    response_model=CampusListResponse,
    summary="Listar sedes",
    responses=_ERROR_RESPONSES,
)
def list_campuses(
    service: OrgService,
    status: Annotated[CatalogStatus | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> CampusListResponse:
    return service.list_campuses(status=status, limit=limit, offset=offset)


@router.post(
    "/campuses",
    tags=["campuses"],
    status_code=201,
    response_model=CampusResponse,
    summary="Crear sede",
    responses=_ERROR_RESPONSES,
)
def create_campus(payload: CampusCreateRequest, service: OrgService) -> CampusResponse:
    return service.create_campus(payload)


@router.get(
    "/campuses/{id}",
    tags=["campuses"],
    response_model=CampusResponse,
    summary="Consultar sede",
    responses=_ERROR_RESPONSES,
)
def get_campus(
    service: OrgService,
    campus_id: Annotated[UUID, Path(alias="id")],
) -> CampusResponse:
    return service.get_campus(campus_id)


@router.patch(
    "/campuses/{id}",
    tags=["campuses"],
    response_model=CampusResponse,
    summary="Actualizar sede",
    responses=_ERROR_RESPONSES,
)
def update_campus(
    payload: CampusPatchRequest,
    service: OrgService,
    campus_id: Annotated[UUID, Path(alias="id")],
) -> CampusResponse:
    return service.update_campus(campus_id, payload)


@router.delete(
    "/campuses/{id}",
    tags=["campuses"],
    status_code=204,
    summary="Desactivar sede",
    responses=_ERROR_RESPONSES,
)
def deactivate_campus(
    service: OrgService,
    campus_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_campus(campus_id)
    return Response(status_code=204)


@router.get(
    "/shifts",
    tags=["shifts"],
    response_model=ShiftListResponse,
    summary="Listar jornadas",
    responses=_ERROR_RESPONSES,
)
def list_shifts(
    service: OrgService,
    campus_id: Annotated[UUID | None, Query()] = None,
    status: Annotated[CatalogStatus | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ShiftListResponse:
    return service.list_shifts(campus_id=campus_id, status=status, limit=limit, offset=offset)


@router.post(
    "/shifts",
    tags=["shifts"],
    status_code=201,
    response_model=ShiftResponse,
    summary="Crear jornada",
    responses=_ERROR_RESPONSES,
)
def create_shift(payload: ShiftCreateRequest, service: OrgService) -> ShiftResponse:
    return service.create_shift(payload)


@router.get(
    "/shifts/{id}",
    tags=["shifts"],
    response_model=ShiftResponse,
    summary="Consultar jornada",
    responses=_ERROR_RESPONSES,
)
def get_shift(
    service: OrgService,
    shift_id: Annotated[UUID, Path(alias="id")],
) -> ShiftResponse:
    return service.get_shift(shift_id)


@router.patch(
    "/shifts/{id}",
    tags=["shifts"],
    response_model=ShiftResponse,
    summary="Actualizar jornada",
    responses=_ERROR_RESPONSES,
)
def update_shift(
    payload: ShiftPatchRequest,
    service: OrgService,
    shift_id: Annotated[UUID, Path(alias="id")],
) -> ShiftResponse:
    return service.update_shift(shift_id, payload)


@router.delete(
    "/shifts/{id}",
    tags=["shifts"],
    status_code=204,
    summary="Desactivar jornada",
    responses=_ERROR_RESPONSES,
)
def deactivate_shift(
    service: OrgService,
    shift_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_shift(shift_id)
    return Response(status_code=204)
