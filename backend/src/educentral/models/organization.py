"""Sedes y jornadas institucionales de EDU-15."""

from datetime import datetime, time
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class _InstitutionalCatalog:
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    institution_id: Mapped[UUID] = mapped_column(ForeignKey("institutions.id", ondelete="RESTRICT"))
    name: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default=text("'active'"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


def _constraints(table: str):
    return (
        UniqueConstraint("institution_id", "id", name=f"uq_{table}_institution_id_pair"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        CheckConstraint(
            "char_length(name) BETWEEN 1 AND 120 AND name !~ '^[[:space:]]|[[:space:]]$'",
            name="name",
        ),
    )


class Campus(_InstitutionalCatalog, Base):
    __tablename__ = "campuses"
    address: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (
        *_constraints("campuses"),
        Index("uq_campuses_name", "institution_id", func.lower(text("name")), unique=True),
        Index("ix_campuses_catalog", "institution_id", "status", "name"),
        CheckConstraint(
            "address IS NULL OR (char_length(address)<=250 AND address ~ '[^[:space:]]')",
            name="address",
        ),
    )


class Shift(_InstitutionalCatalog, Base):
    __tablename__ = "shifts"
    campus_id: Mapped[UUID] = mapped_column()
    start_time: Mapped[time] = mapped_column()
    end_time: Mapped[time] = mapped_column()
    __table_args__ = (
        *_constraints("shifts"),
        ForeignKeyConstraint(
            ["institution_id", "campus_id"],
            ["campuses.institution_id", "campuses.id"],
            name="fk_shifts_campus",
            ondelete="RESTRICT",
        ),
        Index(
            "uq_shifts_name", "institution_id", "campus_id", func.lower(text("name")), unique=True
        ),
        Index("ix_shifts_catalog", "institution_id", "campus_id", "status", "start_time"),
        CheckConstraint("end_time > start_time AND end_time < TIME '24:00'", name="interval"),
    )
