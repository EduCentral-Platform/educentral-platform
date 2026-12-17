"""Servicio de aplicación para registrar y consultar eventos de auditoría (EDU-21)."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from educentral.core.errors import AppError
from educentral.core.middleware import get_current_request_id
from educentral.core.tenancy import TenantContext
from educentral.domain.audit import (
    AuditEventInput,
    AuditEventRecord,
    AuditFilters,
    AuditResult,
    sanitize_metadata,
)
from educentral.repositories.audit_repository import (
    AuditRepository,
    AuditRepositoryProtocol,
)

AUDIT_READ_PERMISSION = "audit.read"
ALLOWED_AUDIT_SCOPES = frozenset({"institution", "own"})


@dataclass(frozen=True)
class AuditEventPage:
    """Página de eventos de auditoría."""

    items: tuple[AuditEventRecord, ...]
    limit: int
    offset: int
    total: int


class AuditService:
    """Orquesta escritura append-only sanitizada y lectura autorizada por alcance."""

    def __init__(
        self,
        *,
        db: Session | None,
        repository: AuditRepositoryProtocol | None = None,
    ) -> None:
        if repository is not None:
            self._repo: AuditRepositoryProtocol = repository
        else:
            if db is None:
                raise ValueError("Se requiere una sesión DB o un repositorio explícito.")
            self._repo = AuditRepository(db)

    def record(
        self,
        *,
        action: str,
        entity_type: str,
        result: AuditResult,
        institution_id: UUID | None = None,
        actor_user_id: UUID | None = None,
        entity_id: UUID | None = None,
        request_id: str | None = None,
        metadata: Mapping[str, Any] | None = None,
        commit: bool = True,
    ) -> AuditEventRecord:
        """Sanitiza metadatos y persiste un evento append-only."""

        entry = AuditEventInput(
            institution_id=institution_id,
            actor_user_id=actor_user_id,
            action=action.strip()[:120],
            entity_type=entity_type.strip()[:80],
            entity_id=entity_id,
            result=result,
            request_id=(request_id or get_current_request_id())[:64],
            metadata=sanitize_metadata(metadata),
        )
        return self._repo.append(entry, commit=commit)

    def list_events(
        self,
        *,
        tenant: TenantContext,
        filters: AuditFilters,
    ) -> AuditEventPage:
        """Lista eventos de auditoría de la institución activa según el alcance."""

        scopes = tenant.require_permission(
            AUDIT_READ_PERMISSION,
            allowed_scopes=ALLOWED_AUDIT_SCOPES,
        )

        if (
            filters.from_at is not None
            and filters.to_at is not None
            and filters.from_at > filters.to_at
        ):
            raise AppError(
                status_code=422,
                code="INVALID_INPUT",
                message="La fecha inicial no puede ser mayor que la fecha final.",
                details={"field": "from"},
            )

        effective_filters = filters
        if "institution" not in scopes:
            # Con alcance 'own', el actor solo puede consultar sus propios eventos.
            effective_filters = replace(filters, actor_user_id=tenant.actor.user_id)

        items, total = self._repo.list_events(
            institution_id=tenant.institution_id,
            filters=effective_filters,
        )
        return AuditEventPage(
            items=items,
            limit=filters.limit,
            offset=filters.offset,
            total=total,
        )
