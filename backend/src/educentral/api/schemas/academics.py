"""Esquemas Pydantic de configuración académica (HU-005 / EDU-18 / OpenAPI 3.1)."""

from datetime import date
from decimal import Decimal
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

CatalogStatus = Literal["active", "inactive"]
PeriodStatus = Literal["planned", "open", "closed", "inactive"]

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Code = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
WeightPercent = Annotated[
    str, StringConstraints(pattern=r"^(100(\.0{1,2})?|[0-9]{1,2}(\.[0-9]{1,2})?)$")
]

OrderIndex = Annotated[int, Field(ge=0, le=32767)]
YearNumber = Annotated[int, Field(ge=1900, le=9999)]


def format_weight(value: Decimal) -> str:
    """Normaliza el peso numérico a dos decimales para el contrato HTTP."""

    return f"{value.quantize(Decimal('0.01')):.2f}"


def _require_some_field(model: BaseModel, editable: set[str], label: str) -> None:
    if not editable:
        raise ValueError(f"Debes enviar al menos un campo editable: {label}.")
    for field_name in editable:
        if getattr(model, field_name) is None:
            raise ValueError(f"El campo {field_name} no puede ser nulo.")


class AcademicYear(BaseModel):
    """Año académico."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    year: YearNumber
    start_date: date
    end_date: date
    status: CatalogStatus

    @classmethod
    def from_model(cls, row: Any) -> "AcademicYear":
        return cls(
            id=row.id,
            year=row.year,
            start_date=row.start_date,
            end_date=row.end_date,
            status="active" if row.status == "active" else "inactive",
        )


class AcademicYearCreate(BaseModel):
    """Alta de año académico."""

    model_config = ConfigDict(extra="forbid")

    year: YearNumber
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def _validate_range(self) -> "AcademicYearCreate":
        if self.end_date < self.start_date:
            raise ValueError("La fecha final debe ser igual o posterior al inicio.")
        return self


class AcademicYearPatch(BaseModel):
    """Edición de fechas de un año académico."""

    model_config = ConfigDict(extra="forbid")

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def _validate_fields(self) -> "AcademicYearPatch":
        _require_some_field(self, set(self.model_fields_set), "start_date o end_date")
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("La fecha final debe ser igual o posterior al inicio.")
        return self


class AcademicYearList(BaseModel):
    """Listado paginado de años académicos."""

    model_config = ConfigDict(extra="forbid")

    items: list[AcademicYear]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class GradeLevel(BaseModel):
    """Grado escolar."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: Name
    order_index: OrderIndex
    status: CatalogStatus

    @classmethod
    def from_model(cls, row: Any) -> "GradeLevel":
        return cls(
            id=row.id,
            name=row.name,
            order_index=row.order_index,
            status="active" if row.status == "active" else "inactive",
        )


class GradeLevelCreate(BaseModel):
    """Alta de grado escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name
    order_index: OrderIndex


class GradeLevelPatch(BaseModel):
    """Edición parcial de grado escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name | None = None
    order_index: OrderIndex | None = None

    @model_validator(mode="after")
    def _validate_fields(self) -> "GradeLevelPatch":
        _require_some_field(self, set(self.model_fields_set), "name u order_index")
        return self


class GradeLevelList(BaseModel):
    """Listado paginado de grados escolares."""

    model_config = ConfigDict(extra="forbid")

    items: list[GradeLevel]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class Group(BaseModel):
    """Grupo escolar."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: Name
    shift_id: UUID
    grade_level_id: UUID
    academic_year_id: UUID
    status: CatalogStatus

    @classmethod
    def from_model(cls, row: Any) -> "Group":
        return cls(
            id=row.id,
            name=row.name,
            shift_id=row.shift_id,
            grade_level_id=row.grade_level_id,
            academic_year_id=row.academic_year_id,
            status="active" if row.status == "active" else "inactive",
        )


class GroupCreate(BaseModel):
    """Alta de grupo escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name
    shift_id: UUID
    grade_level_id: UUID
    academic_year_id: UUID


class GroupPatch(BaseModel):
    """Edición parcial de grupo escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name | None = None

    @model_validator(mode="after")
    def _validate_fields(self) -> "GroupPatch":
        _require_some_field(self, set(self.model_fields_set), "name")
        return self


class GroupList(BaseModel):
    """Listado paginado de grupos escolares."""

    model_config = ConfigDict(extra="forbid")

    items: list[Group]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class Subject(BaseModel):
    """Materia escolar."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: Name
    code: Code
    status: CatalogStatus

    @classmethod
    def from_model(cls, row: Any) -> "Subject":
        return cls(
            id=row.id,
            name=row.name,
            code=row.code,
            status="active" if row.status == "active" else "inactive",
        )


class SubjectCreate(BaseModel):
    """Alta de materia escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name
    code: Code


class SubjectPatch(BaseModel):
    """Edición parcial de materia escolar."""

    model_config = ConfigDict(extra="forbid")

    name: Name | None = None

    @model_validator(mode="after")
    def _validate_fields(self) -> "SubjectPatch":
        _require_some_field(self, set(self.model_fields_set), "name")
        return self


class SubjectList(BaseModel):
    """Listado paginado de materias escolares."""

    model_config = ConfigDict(extra="forbid")

    items: list[Subject]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class Period(BaseModel):
    """Periodo académico."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: Name
    academic_year_id: UUID
    start_date: date
    end_date: date
    weight_percent: WeightPercent
    status: PeriodStatus
    version: int = Field(ge=1)

    @classmethod
    def from_model(cls, row: Any) -> "Period":
        return cls(
            id=row.id,
            name=row.name,
            academic_year_id=row.academic_year_id,
            start_date=row.start_date,
            end_date=row.end_date,
            weight_percent=format_weight(row.weight_percent),
            status=row.status,
            version=row.version,
        )


class PeriodCreate(BaseModel):
    """Alta de periodo académico planificado."""

    model_config = ConfigDict(extra="forbid")

    name: Name
    academic_year_id: UUID
    start_date: date
    end_date: date
    weight_percent: WeightPercent

    @model_validator(mode="after")
    def _validate_range(self) -> "PeriodCreate":
        if self.end_date < self.start_date:
            raise ValueError("La fecha final debe ser igual o posterior al inicio.")
        return self


class PeriodPatch(BaseModel):
    """Edición de un periodo planificado con control de versión."""

    model_config = ConfigDict(extra="forbid")

    name: Name | None = None
    start_date: date | None = None
    end_date: date | None = None
    weight_percent: WeightPercent | None = None
    expected_version: int = Field(ge=1)

    @model_validator(mode="after")
    def _validate_fields(self) -> "PeriodPatch":
        editable = set(self.model_fields_set) - {"expected_version"}
        _require_some_field(self, editable, "name, fechas o weight_percent")
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("La fecha final debe ser igual o posterior al inicio.")
        return self


class PeriodList(BaseModel):
    """Listado paginado de periodos académicos."""

    model_config = ConfigDict(extra="forbid")

    items: list[Period]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class PeriodOpen(BaseModel):
    """Solicitud para abrir un periodo planificado."""

    model_config = ConfigDict(extra="forbid")

    expected_version: int = Field(ge=1)
