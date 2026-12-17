"""Esquemas Pydantic de resultados ponderados alineados con OpenAPI 3.1 (EDU-10)."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from educentral.domain.grading import EnrollmentGradeResult, format_grade
from educentral.services.grading_service import SchemeResultsPage


class GradeResultResponse(BaseModel):
    """Resultado calculado para una matrícula dentro de un esquema."""

    model_config = ConfigDict(extra="forbid")

    enrollment_id: UUID
    final_grade: str | None = Field(
        default=None,
        pattern=r"^-?(0|[1-9][0-9]{0,2})(\.[0-9]{1,2})?$",
    )
    status: Literal["complete", "incomplete"]
    missing_required_component_ids: list[UUID]

    @classmethod
    def from_domain(
        cls,
        result: EnrollmentGradeResult,
        *,
        precision: int,
    ) -> "GradeResultResponse":
        """Convierte el resultado de dominio serializando el Decimal como texto."""

        formatted = (
            format_grade(result.final_grade, precision) if result.final_grade is not None else None
        )
        return cls(
            enrollment_id=result.enrollment_id,
            final_grade=formatted,
            status=result.status,
            missing_required_component_ids=list(result.missing_required_component_ids),
        )


class GradeResultPageResponse(BaseModel):
    """Respuesta paginada de ``GET /api/v1/grading-schemes/{id}/results``."""

    model_config = ConfigDict(extra="forbid")

    items: list[GradeResultResponse]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)
    scheme_id: UUID
    version: int = Field(ge=1)

    @classmethod
    def from_domain(cls, page: SchemeResultsPage) -> "GradeResultPageResponse":
        """Construye la respuesta paginada desde el resultado del servicio."""

        return cls(
            items=[
                GradeResultResponse.from_domain(item, precision=page.precision)
                for item in page.items
            ],
            limit=page.limit,
            offset=page.offset,
            total=page.total,
            scheme_id=page.scheme_id,
            version=page.version,
        )
