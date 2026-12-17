"""Entidad ORM de auditoría append-only (EDU-21 / HT-003)."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class AuditLog(Base):
    """Registro inmutable (append-only) de eventos sensibles y accesos protegidos."""

    __tablename__ = "audit_log"
    __table_args__ = (
        CheckConstraint("char_length(action) BETWEEN 1 AND 120", name="action_len"),
        CheckConstraint("char_length(entity_type) BETWEEN 1 AND 80", name="entity_type_len"),
        CheckConstraint("result IN ('success','denied','error')", name="result"),
        CheckConstraint("char_length(request_id) BETWEEN 1 AND 64", name="request_id_len"),
        CheckConstraint(
            "metadata IS NULL OR jsonb_typeof(metadata) = 'object'",
            name="metadata_object",
        ),
        ForeignKeyConstraint(
            ["institution_id", "actor_user_id"],
            ["memberships.institution_id", "memberships.user_id"],
            name="fk_audit_log_membership",
        ),
        Index("audit_log_tenant_time_idx", "institution_id", text("created_at DESC"), "id"),
        Index("audit_log_request_idx", "request_id"),
        Index(
            "audit_log_entity_idx",
            "institution_id",
            "entity_id",
            postgresql_where=text("entity_id IS NOT NULL"),
        ),
        Index(
            "audit_log_action_idx",
            "institution_id",
            "action",
            text("created_at DESC"),
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    institution_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("institutions.id"),
        nullable=True,
    )
    actor_user_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=True,
    )
    action: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    result: Mapped[str] = mapped_column(Text, nullable=False)
    request_id: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_: Mapped[dict[str, Any] | None] = mapped_column(
        "metadata",
        JSONB(none_as_null=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
