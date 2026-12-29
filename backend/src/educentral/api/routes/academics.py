"""Router HTTP de configuración académica: años, grados, grupos, materias y periodos."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query, Request, Response
from sqlalchemy.orm import Session

from educentral.api.deps import CSRF_HEADER_NAME, get_app_settings, get_auth_service, get_db
from educentral.api.schemas.academics import (
    AcademicYear,
    AcademicYearCreate,
    AcademicYearList,
    AcademicYearPatch,
    GradeLevel,
    GradeLevelCreate,
    GradeLevelList,
    GradeLevelPatch,
    Group,
    GroupCreate,
    GroupList,
    GroupPatch,
    Period,
    PeriodCreate,
    PeriodList,
    PeriodOpen,
    PeriodPatch,
    PeriodStatus,
    Subject,
    SubjectCreate,
    SubjectList,
    SubjectPatch,
)
from educentral.api.schemas.auth import ErrorResponse
from educentral.config import Settings
from educentral.core.errors import AppError
from educentral.core.security import constant_time_equals
from educentral.services.academics import AcademicService
from educentral.services.auth_service import AuthService

router = APIRouter()

_ERROR_RESPONSES = {
    401: {"model": ErrorResponse},
    403: {"model": ErrorResponse},
    404: {"model": ErrorResponse},
    409: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
    500: {"model": ErrorResponse},
}


def get_academic_service(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    db: Annotated[Session, Depends(get_db)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> AcademicService:
    """Resuelve la sesión activa, valida CSRF en escrituras y construye el servicio."""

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
    return AcademicService(db=db, actor=actor)


AcademicServiceDep = Annotated[AcademicService, Depends(get_academic_service)]


@router.get(
    "/academic-years",
    tags=["academic-years"],
    response_model=AcademicYearList,
    summary="Listar años académicos",
    responses=_ERROR_RESPONSES,
)
def list_academic_years(
    service: AcademicServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> AcademicYearList:
    return service.list_academic_years(limit=limit, offset=offset)


@router.post(
    "/academic-years",
    tags=["academic-years"],
    status_code=201,
    response_model=AcademicYear,
    summary="Crear año académico",
    responses=_ERROR_RESPONSES,
)
def create_academic_year(payload: AcademicYearCreate, service: AcademicServiceDep) -> AcademicYear:
    return service.create_academic_year(payload)


@router.get(
    "/academic-years/{id}",
    tags=["academic-years"],
    response_model=AcademicYear,
    summary="Consultar año académico",
    responses=_ERROR_RESPONSES,
)
def get_academic_year(
    service: AcademicServiceDep,
    year_id: Annotated[UUID, Path(alias="id")],
) -> AcademicYear:
    return service.get_academic_year(year_id)


@router.patch(
    "/academic-years/{id}",
    tags=["academic-years"],
    response_model=AcademicYear,
    summary="Actualizar año académico",
    responses=_ERROR_RESPONSES,
)
def update_academic_year(
    payload: AcademicYearPatch,
    service: AcademicServiceDep,
    year_id: Annotated[UUID, Path(alias="id")],
) -> AcademicYear:
    return service.update_academic_year(year_id, payload)


@router.delete(
    "/academic-years/{id}",
    tags=["academic-years"],
    status_code=204,
    summary="Desactivar año académico",
    responses=_ERROR_RESPONSES,
)
def deactivate_academic_year(
    service: AcademicServiceDep,
    year_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_academic_year(year_id)
    return Response(status_code=204)


@router.get(
    "/grade-levels",
    tags=["grade-levels"],
    response_model=GradeLevelList,
    summary="Listar grados",
    responses=_ERROR_RESPONSES,
)
def list_grade_levels(
    service: AcademicServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> GradeLevelList:
    return service.list_grade_levels(limit=limit, offset=offset)


@router.post(
    "/grade-levels",
    tags=["grade-levels"],
    status_code=201,
    response_model=GradeLevel,
    summary="Crear grado",
    responses=_ERROR_RESPONSES,
)
def create_grade_level(payload: GradeLevelCreate, service: AcademicServiceDep) -> GradeLevel:
    return service.create_grade_level(payload)


@router.get(
    "/grade-levels/{id}",
    tags=["grade-levels"],
    response_model=GradeLevel,
    summary="Consultar grado",
    responses=_ERROR_RESPONSES,
)
def get_grade_level(
    service: AcademicServiceDep,
    grade_id: Annotated[UUID, Path(alias="id")],
) -> GradeLevel:
    return service.get_grade_level(grade_id)


@router.patch(
    "/grade-levels/{id}",
    tags=["grade-levels"],
    response_model=GradeLevel,
    summary="Actualizar grado",
    responses=_ERROR_RESPONSES,
)
def update_grade_level(
    payload: GradeLevelPatch,
    service: AcademicServiceDep,
    grade_id: Annotated[UUID, Path(alias="id")],
) -> GradeLevel:
    return service.update_grade_level(grade_id, payload)


@router.delete(
    "/grade-levels/{id}",
    tags=["grade-levels"],
    status_code=204,
    summary="Desactivar grado",
    responses=_ERROR_RESPONSES,
)
def deactivate_grade_level(
    service: AcademicServiceDep,
    grade_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_grade_level(grade_id)
    return Response(status_code=204)


@router.get(
    "/groups",
    tags=["groups"],
    response_model=GroupList,
    summary="Listar grupos",
    responses=_ERROR_RESPONSES,
)
def list_groups(
    service: AcademicServiceDep,
    academic_year_id: UUID | None = None,
    shift_id: UUID | None = None,
    campus_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> GroupList:
    return service.list_groups(
        academic_year_id=academic_year_id,
        shift_id=shift_id,
        campus_id=campus_id,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/groups",
    tags=["groups"],
    status_code=201,
    response_model=Group,
    summary="Crear grupo",
    responses=_ERROR_RESPONSES,
)
def create_group(payload: GroupCreate, service: AcademicServiceDep) -> Group:
    return service.create_group(payload)


@router.get(
    "/groups/{id}",
    tags=["groups"],
    response_model=Group,
    summary="Consultar grupo",
    responses=_ERROR_RESPONSES,
)
def get_group(
    service: AcademicServiceDep,
    group_id: Annotated[UUID, Path(alias="id")],
) -> Group:
    return service.get_group(group_id)


@router.patch(
    "/groups/{id}",
    tags=["groups"],
    response_model=Group,
    summary="Actualizar grupo",
    responses=_ERROR_RESPONSES,
)
def update_group(
    payload: GroupPatch,
    service: AcademicServiceDep,
    group_id: Annotated[UUID, Path(alias="id")],
) -> Group:
    return service.update_group(group_id, payload)


@router.delete(
    "/groups/{id}",
    tags=["groups"],
    status_code=204,
    summary="Desactivar grupo",
    responses=_ERROR_RESPONSES,
)
def deactivate_group(
    service: AcademicServiceDep,
    group_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_group(group_id)
    return Response(status_code=204)


@router.get(
    "/subjects",
    tags=["subjects"],
    response_model=SubjectList,
    summary="Listar materias",
    responses=_ERROR_RESPONSES,
)
def list_subjects(
    service: AcademicServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> SubjectList:
    return service.list_subjects(limit=limit, offset=offset)


@router.post(
    "/subjects",
    tags=["subjects"],
    status_code=201,
    response_model=Subject,
    summary="Crear materia",
    responses=_ERROR_RESPONSES,
)
def create_subject(payload: SubjectCreate, service: AcademicServiceDep) -> Subject:
    return service.create_subject(payload)


@router.get(
    "/subjects/{id}",
    tags=["subjects"],
    response_model=Subject,
    summary="Consultar materia",
    responses=_ERROR_RESPONSES,
)
def get_subject(
    service: AcademicServiceDep,
    subject_id: Annotated[UUID, Path(alias="id")],
) -> Subject:
    return service.get_subject(subject_id)


@router.patch(
    "/subjects/{id}",
    tags=["subjects"],
    response_model=Subject,
    summary="Actualizar materia",
    responses=_ERROR_RESPONSES,
)
def update_subject(
    payload: SubjectPatch,
    service: AcademicServiceDep,
    subject_id: Annotated[UUID, Path(alias="id")],
) -> Subject:
    return service.update_subject(subject_id, payload)


@router.delete(
    "/subjects/{id}",
    tags=["subjects"],
    status_code=204,
    summary="Desactivar materia",
    responses=_ERROR_RESPONSES,
)
def deactivate_subject(
    service: AcademicServiceDep,
    subject_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_subject(subject_id)
    return Response(status_code=204)


@router.get(
    "/periods",
    tags=["periods"],
    response_model=PeriodList,
    summary="Listar periodos",
    responses=_ERROR_RESPONSES,
)
def list_periods(
    service: AcademicServiceDep,
    academic_year_id: UUID | None = None,
    status: PeriodStatus | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PeriodList:
    return service.list_periods(
        academic_year_id=academic_year_id,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/periods",
    tags=["periods"],
    status_code=201,
    response_model=Period,
    summary="Crear periodo académico",
    responses=_ERROR_RESPONSES,
)
def create_period(payload: PeriodCreate, service: AcademicServiceDep) -> Period:
    return service.create_period(payload)


@router.get(
    "/periods/{id}",
    tags=["periods"],
    response_model=Period,
    summary="Consultar periodo académico",
    responses=_ERROR_RESPONSES,
)
def get_period(
    service: AcademicServiceDep,
    period_id: Annotated[UUID, Path(alias="id")],
) -> Period:
    return service.get_period(period_id)


@router.patch(
    "/periods/{id}",
    tags=["periods"],
    response_model=Period,
    summary="Actualizar periodo académico",
    responses=_ERROR_RESPONSES,
)
def update_period(
    payload: PeriodPatch,
    service: AcademicServiceDep,
    period_id: Annotated[UUID, Path(alias="id")],
) -> Period:
    return service.update_period(period_id, payload)


@router.delete(
    "/periods/{id}",
    tags=["periods"],
    status_code=204,
    summary="Desactivar periodo académico",
    responses=_ERROR_RESPONSES,
)
def deactivate_period(
    service: AcademicServiceDep,
    period_id: Annotated[UUID, Path(alias="id")],
) -> Response:
    service.deactivate_period(period_id)
    return Response(status_code=204)


@router.post(
    "/periods/{id}/open",
    tags=["periods"],
    response_model=Period,
    summary="Abrir periodo planificado",
    responses=_ERROR_RESPONSES,
)
def open_period(
    payload: PeriodOpen,
    service: AcademicServiceDep,
    period_id: Annotated[UUID, Path(alias="id")],
) -> Period:
    return service.open_period(period_id, payload)
