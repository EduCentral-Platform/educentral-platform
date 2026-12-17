"""Repositorio SQLAlchemy append-only para ``audit_log`` (EDU-21)."""

from typing import Protocol, cast
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.domain.audit import (
    AuditEventInput,
    AuditEventRecord,
    AuditFilters,
    AuditResult,
)
from educentral.models.audit import AuditLog


class AuditRepositoryProtocol(Protocol):
    """Contrato append-only de auditoría (sin métodos de actualización ni borrado)."""

    def append(self, entry: AuditEventInput, *, commit: bool = False) -> AuditEventRecord: ...

    def list_events(
        self,
        *,
        institution_id: UUID,
        filters: AuditFilters,
    ) -> tuple[tuple[AuditEventRecord, ...], int]: ...


def _to_record(row: AuditLog) -> AuditEventRecord:
    return AuditEventRecord(
        id=row.id,
        institution_id=row.institution_id,
        actor_user_id=row.actor_user_id,
        action=row.action,
        entity_type=row.entity_type,
        entity_id=row.entity_id,
        result=cast(AuditResult, row.result),
        request_id=row.request_id,
        metadata=row.metadata_,
        created_at=row.created_at,
    )


class AuditRepository:
    """Implementación PostgreSQL append-only de ``audit_log``."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def append(self, entry: AuditEventInput, *, commit: bool = False) -> AuditEventRecord:
        """Inserta un evento inmutable respetando el contexto RLS si hay institución."""

        if entry.institution_id is not None:
            set_tenant_context(self._db, entry.institution_id)

        row = AuditLog(
            institution_id=entry.institution_id,
            actor_user_id=entry.actor_user_id,
            action=entry.action,
            entity_type=entry.entity_type,
            entity_id=entry.entity_id,
            result=entry.result,
            request_id=entry.request_id,
            metadata_=entry.metadata,
        )
        self._db.add(row)
        self._db.flush()
        if commit:
            self._db.commit()
        return _to_record(row)

    def list_events(
        self,
        *,
        institution_id: UUID,
        filters: AuditFilters,
    ) -> tuple[tuple[AuditEventRecord, ...], int]:
        """Consulta eventos de la institución activa con filtros y orden estable."""

        set_tenant_context(self._db, institution_id)

        conditions = [AuditLog.institution_id == institution_id]
        if filters.action is not None:
            conditions.append(AuditLog.action == filters.action)
        if filters.entity_id is not None:
            conditions.append(AuditLog.entity_id == filters.entity_id)
        if filters.from_at is not None:
            conditions.append(AuditLog.created_at >= filters.from_at)
        if filters.to_at is not None:
            conditions.append(AuditLog.created_at <= filters.to_at)
        if filters.actor_user_id is not None:
            conditions.append(AuditLog.actor_user_id == filters.actor_user_id)

        total = int(self._db.scalar(select(func.count(AuditLog.id)).where(*conditions)) or 0)
        if total == 0:
            return (), 0

        stmt = (
            select(AuditLog)
            .where(*conditions)
            .order_by(AuditLog.created_at.desc(), AuditLog.id.desc())
            .limit(filters.limit)
            .offset(filters.offset)
        )
        rows = self._db.scalars(stmt).all()
        return tuple(_to_record(row) for row in rows), total
