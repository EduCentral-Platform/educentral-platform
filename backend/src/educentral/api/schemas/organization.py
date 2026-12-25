"""Esquemas Pydantic de institución, sedes y jornadas (EDU-15 / OpenAPI 3.1)."""

from datetime import time
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from educentral.models.identity import Institution
from educentral.models.organization import Campus, Shift

CatalogStatus = Literal["active", "inactive"]


def _strip_required(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("El campo no puede estar vacío.")
    return cleaned


def _strip_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _validate_iana_timezone(value: str) -> str:
    cleaned = _strip_required(value)
    try:
        ZoneInfo(cleaned)
    except (ZoneInfoNotFoundError, KeyError, ValueError) as exc:
        raise ValueError("Zona horaria IANA inválida.") from exc
    return cleaned


def _format_time(value: time) -> str:
    return value.strftime("%H:%M:%S")


class InstitutionResponse(BaseModel):
    """Configuración y marca de la institución activa."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: str
    legal_name: str | None
    nit: str | None
    timezone: str
    primary_color: str | None
    slug: str
    status: CatalogStatus
    has_logo: bool
    version: int = Field(ge=1)

    @classmethod
    def from_model(cls, inst: Institution) -> "InstitutionResponse":
        return cls(
            id=inst.id,
            name=inst.name,
            legal_name=inst.legal_name,
            nit=inst.nit,
            timezone=inst.timezone,
            primary_color=inst.primary_color,
            slug=inst.slug,
            status="active" if inst.status == "active" else "inactive",
            has_logo=bool(inst.logo_ref),
            version=inst.version,
        )


class InstitutionPatchRequest(BaseModel):
    """Actualización parcial de la institución activa con control de versión."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=160)
    legal_name: str | None = Field(default=None, max_length=160)
    nit: str | None = Field(default=None, max_length=20)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)
    primary_color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    expected_version: int = Field(ge=1)

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str | None) -> str | None:
        return _strip_required(value) if value is not None else None

    @field_validator("legal_name", "nit")
    @classmethod
    def _clean_optional(cls, value: str | None) -> str | None:
        return _strip_optional(value)

    @field_validator("timezone")
    @classmethod
    def _clean_timezone(cls, value: str | None) -> str | None:
        return _validate_iana_timezone(value) if value is not None else None

    @model_validator(mode="after")
    def _require_at_least_one_change(self) -> "InstitutionPatchRequest":
        editable = self.model_fields_set - {"expected_version"}
        if not editable:
            raise ValueError("Debes enviar al menos un campo editable.")
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("El nombre de la institución no puede ser nulo.")
        if "timezone" in self.model_fields_set and self.timezone is None:
            raise ValueError("La zona horaria no puede ser nula.")
        return self


class CampusResponse(BaseModel):
    """Sede institucional."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: str
    address: str | None
    status: CatalogStatus

    @classmethod
    def from_model(cls, campus: Campus) -> "CampusResponse":
        return cls(
            id=campus.id,
            name=campus.name,
            address=campus.address,
            status="active" if campus.status == "active" else "inactive",
        )


class CampusCreateRequest(BaseModel):
    """Alta de sede institucional."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    address: str | None = Field(default=None, max_length=250)

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str) -> str:
        return _strip_required(value)

    @field_validator("address")
    @classmethod
    def _clean_address(cls, value: str | None) -> str | None:
        return _strip_optional(value)


class CampusPatchRequest(BaseModel):
    """Edición parcial de sede institucional."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=120)
    address: str | None = Field(default=None, max_length=250)
    status: CatalogStatus | None = None

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str | None) -> str | None:
        return _strip_required(value) if value is not None else None

    @field_validator("address")
    @classmethod
    def _clean_address(cls, value: str | None) -> str | None:
        return _strip_optional(value)

    @model_validator(mode="after")
    def _require_at_least_one_field(self) -> "CampusPatchRequest":
        if not self.model_fields_set:
            raise ValueError("Debes enviar al menos un campo para actualizar.")
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("El nombre de la sede no puede ser nulo.")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("El estado de la sede no puede ser nulo.")
        return self


class CampusListResponse(BaseModel):
    """Listado paginado de sedes."""

    model_config = ConfigDict(extra="forbid")

    items: list[CampusResponse]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)


class ShiftResponse(BaseModel):
    """Jornada escolar asociada a una sede."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    campus_id: UUID
    name: str
    start_time: str
    end_time: str
    status: CatalogStatus

    @classmethod
    def from_model(cls, shift: Shift) -> "ShiftResponse":
        return cls(
            id=shift.id,
            campus_id=shift.campus_id,
            name=shift.name,
            start_time=_format_time(shift.start_time),
            end_time=_format_time(shift.end_time),
            status="active" if shift.status == "active" else "inactive",
        )


class ShiftCreateRequest(BaseModel):
    """Alta de jornada en hora local (sin zona)."""

    model_config = ConfigDict(extra="forbid")

    campus_id: UUID
    name: str = Field(min_length=1, max_length=120)
    start_time: time
    end_time: time

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str) -> str:
        return _strip_required(value)

    @model_validator(mode="after")
    def _validate_interval(self) -> "ShiftCreateRequest":
        if self.start_time.tzinfo is not None or self.end_time.tzinfo is not None:
            raise ValueError("Las horas deben enviarse sin zona horaria (HH:MM:SS).")
        if self.end_time <= self.start_time:
            raise ValueError("La hora de fin debe ser mayor que la hora de inicio.")
        return self


class ShiftPatchRequest(BaseModel):
    """Edición parcial de jornada."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=120)
    start_time: time | None = None
    end_time: time | None = None
    status: CatalogStatus | None = None

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str | None) -> str | None:
        return _strip_required(value) if value is not None else None

    @model_validator(mode="after")
    def _validate_fields(self) -> "ShiftPatchRequest":
        if not self.model_fields_set:
            raise ValueError("Debes enviar al menos un campo para actualizar.")
        for field_name in ("name", "start_time", "end_time", "status"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"El campo {field_name} no puede ser nulo.")
        if self.start_time is not None and self.start_time.tzinfo is not None:
            raise ValueError("La hora de inicio no debe incluir zona horaria.")
        if self.end_time is not None and self.end_time.tzinfo is not None:
            raise ValueError("La hora de fin no debe incluir zona horaria.")
        return self


class ShiftListResponse(BaseModel):
    """Listado paginado de jornadas."""

    model_config = ConfigDict(extra="forbid")

    items: list[ShiftResponse]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)
