"""Esquemas Pydantic del módulo de informes alineados con OpenAPI 3.1 (EDU-10)."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from educentral.domain.reports import AcademicReportRow, format_report_grade
from educentral.services.reports_service import AcademicReportPage


class AcademicReportRowResponse(BaseModel):
    """Fila consolidada de asistencia, nota final y pendientes."""

    model_config = ConfigDict(extra="forbid")

    enrollment_id: UUID
    assignment_id: UUID
    period_id: UUID
    final_grade: str | None = Field(
        default=None,
        pattern=r"^-?(0|[1-9][0-9]{0,2})(\.[0-9]{1,2})?$",
    )
    attendance_confirmed: int = Field(ge=0)
    attendance_present_or_late: int = Field(ge=0)
    pending_required_grades: int = Field(ge=0)

    @classmethod
    def from_domain(cls, row: AcademicReportRow) -> "AcademicReportRowResponse":
        """Serializa el ``Decimal`` final como texto según la precisión de la escala."""

        return cls(
            enrollment_id=row.enrollment_id,
            assignment_id=row.assignment_id,
            period_id=row.period_id,
            final_grade=format_report_grade(row.final_grade, row.scale_precision),
            attendance_confirmed=row.attendance_confirmed,
            attendance_present_or_late=row.attendance_present_or_late,
            pending_required_grades=row.pending_required_grades,
        )


class AcademicReportRowListResponse(BaseModel):
    """Respuesta paginada de ``GET /api/v1/reports/academic``."""

    model_config = ConfigDict(extra="forbid")

    items: list[AcademicReportRowResponse]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)

    @classmethod
    def from_domain(cls, page: AcademicReportPage) -> "AcademicReportRowListResponse":
        """Construye la respuesta paginada desde el resultado del servicio."""

        return cls(
            items=[AcademicReportRowResponse.from_domain(item) for item in page.items],
            limit=page.limit,
            offset=page.offset,
            total=page.total,
        )
