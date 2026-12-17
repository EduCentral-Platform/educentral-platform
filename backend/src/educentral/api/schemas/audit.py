"""Esquemas Pydantic de auditoría alineados con OpenAPI 3.1 (EDU-10 / EDU-21)."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from educentral.domain.audit import AuditEventRecord
from educentral.services.audit_service import AuditEventPage


class AuditEventResponse(BaseModel):
    """Evento de auditoría expuesto por ``GET /api/v1/audit-events``."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    actor_user_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    result: Literal["success", "denied", "error"]
    request_id: str
    created_at: datetime

    @classmethod
    def from_domain(cls, record: AuditEventRecord) -> "AuditEventResponse":
        """Construye la respuesta pública sin exponer metadatos internos sensibles."""

        return cls(
            id=record.id,
            actor_user_id=record.actor_user_id,
            action=record.action,
            entity_type=record.entity_type,
            entity_id=record.entity_id,
            result=record.result,
            request_id=record.request_id,
            created_at=record.created_at,
        )


class AuditEventListResponse(BaseModel):
    """Respuesta paginada de ``GET /api/v1/audit-events``."""

    model_config = ConfigDict(extra="forbid")

    items: list[AuditEventResponse]
    limit: int = Field(ge=1, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)

    @classmethod
    def from_domain(cls, page: AuditEventPage) -> "AuditEventListResponse":
        """Construye la respuesta paginada desde el resultado del servicio."""

        return cls(
            items=[AuditEventResponse.from_domain(item) for item in page.items],
            limit=page.limit,
            offset=page.offset,
            total=page.total,
        )
