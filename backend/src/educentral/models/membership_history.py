"""Registro de transiciones de membresía y control de concurrencia institucional."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class AdminGuard(Base):
    __tablename__ = "institution_admin_guards"

    institution_id: Mapped[UUID] = mapped_column(
        ForeignKey("institutions.id", ondelete="CASCADE"), primary_key=True
    )
    initialized: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))


class MembershipEvent(Base):
    __tablename__ = "membership_events"
    __table_args__ = (
        ForeignKeyConstraint(
            ["institution_id", "membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_membership_events_target",
        ),
        ForeignKeyConstraint(
            ["institution_id", "actor_user_id"],
            ["memberships.institution_id", "memberships.user_id"],
            name="fk_membership_events_actor",
        ),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        Index("ix_membership_events_timeline", "institution_id", "membership_id", "occurred_at"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    institution_id: Mapped[UUID]
    membership_id: Mapped[UUID]
    actor_user_id: Mapped[UUID | None]
    status: Mapped[str] = mapped_column(Text)
    db_actor: Mapped[str] = mapped_column(Text, server_default=text("session_user"))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.clock_timestamp()
    )
