"""Router HTTP de informes académicos y exportación CSV (/api/v1/reports/*)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from educentral.api.deps import get_app_settings, get_auth_service, get_db
from educentral.api.schemas.auth import ErrorResponse
from educentral.api.schemas.reports import AcademicReportRowListResponse
from educentral.config import Settings
from educentral.core.middleware import generate_request_id
from educentral.domain.reports import ReportFilters
from educentral.services.auth_service import AuthService
from educentral.services.reports_service import ReportsService

router = APIRouter(prefix="/reports", tags=["reports"])


def get_reports_service(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    db: Annotated[Session, Depends(get_db)],
    app_settings: Annotated[Settings, Depends(get_app_settings)],
) -> ReportsService:
    """Resuelve la sesión activa y construye el servicio de informes."""

    session_token = request.cookies.get(app_settings.session_cookie_name)
    actor = auth.get_me(session_token=session_token)
    return ReportsService(db=db, actor=actor)


@router.get(
    "/academic",
    response_model=AcademicReportRowListResponse,
    summary="Listar resultados académicos autorizados",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def get_academic_report(
    service: Annotated[ReportsService, Depends(get_reports_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
    period_id: Annotated[UUID | None, Query()] = None,
    campus_id: Annotated[UUID | None, Query()] = None,
    shift_id: Annotated[UUID | None, Query()] = None,
    group_id: Annotated[UUID | None, Query()] = None,
    assignment_id: Annotated[UUID | None, Query()] = None,
) -> AcademicReportRowListResponse:
    """Devuelve filas filtradas y paginadas de asistencia, nota final y pendientes."""

    filters = ReportFilters(
        period_id=period_id,
        campus_id=campus_id,
        shift_id=shift_id,
        group_id=group_id,
        assignment_id=assignment_id,
    )
    page = service.get_academic_report(filters=filters, limit=limit, offset=offset)
    return AcademicReportRowListResponse.from_domain(page)


@router.get(
    "/academic/export",
    summary="Exportar informe autorizado",
    description="Exige además reports.read. CSV UTF-8 sin fórmulas, con auditoría de la entrega.",
    responses={
        200: {
            "description": "Operación completada.",
            "content": {"text/csv": {"schema": {"type": "string", "format": "binary"}}},
            "headers": {
                "Content-Disposition": {
                    "description": "Descarga como archivo.",
                    "schema": {"type": "string"},
                },
                "Cache-Control": {
                    "schema": {"type": "string", "const": "private, no-store"},
                },
            },
        },
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def export_academic_report(
    request: Request,
    service: Annotated[ReportsService, Depends(get_reports_service)],
    period_id: Annotated[UUID | None, Query()] = None,
    campus_id: Annotated[UUID | None, Query()] = None,
    shift_id: Annotated[UUID | None, Query()] = None,
    group_id: Annotated[UUID | None, Query()] = None,
    assignment_id: Annotated[UUID | None, Query()] = None,
) -> Response:
    """Exporta en CSV UTF-8 neutralizado contra fórmulas y registra auditoría."""

    filters = ReportFilters(
        period_id=period_id,
        campus_id=campus_id,
        shift_id=shift_id,
        group_id=group_id,
        assignment_id=assignment_id,
    )
    request_id = getattr(request.state, "request_id", None) or generate_request_id()
    csv_body = service.export_academic_report_csv(filters=filters, request_id=str(request_id))
    return Response(
        content=csv_body.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="academic-report.csv"',
            "Cache-Control": "private, no-store",
        },
    )
