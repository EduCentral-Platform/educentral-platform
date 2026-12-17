"""Router HTTP de resultados de calificación (/api/v1/grading-schemes/{id}/results)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query, Request
from sqlalchemy.orm import Session

from educentral.api.deps import get_app_settings, get_auth_service, get_db
from educentral.api.schemas.auth import ErrorResponse
from educentral.api.schemas.grading import GradeResultPageResponse
from educentral.config import Settings
from educentral.services.auth_service import AuthService
from educentral.services.grading_service import GradingService

router = APIRouter(prefix="/grading-schemes", tags=["grading-schemes"])


def get_grading_service(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    db: Annotated[Session, Depends(get_db)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> GradingService:
    """Resuelve la sesión activa y construye el servicio de resultados."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    actor = auth.get_me(session_token=session_token)
    return GradingService(db=db, actor=actor)


@router.get(
    "/{id}/results",
    response_model=GradeResultPageResponse,
    summary="Consultar resultados y faltantes",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def get_grade_results(
    service: Annotated[GradingService, Depends(get_grading_service)],
    scheme_id: Annotated[UUID, Path(alias="id")],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> GradeResultPageResponse:
    """Devuelve las notas ponderadas y componentes obligatorios faltantes."""

    page = service.get_scheme_results(scheme_id=scheme_id, limit=limit, offset=offset)
    return GradeResultPageResponse.from_domain(page)
