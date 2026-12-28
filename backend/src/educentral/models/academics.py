"""Estructura académica: años, periodos, grados, grupos y materias (HU-005 / EDU-18)."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class _TimestampedRecord:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class AcademicYear(_TimestampedRecord, Base):
    """Año académico con rango de fechas exclusivo por institución."""

    __tablename__ = "academic_years"
    institution_id: Mapped[UUID] = mapped_column(ForeignKey("institutions.id"), primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    year: Mapped[int] = mapped_column(SmallInteger)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(Text, server_default=text("'active'"))
    __table_args__ = (
        UniqueConstraint("institution_id", "year", name="uq_academic_years_institution_year"),
        CheckConstraint("year BETWEEN 1900 AND 9999", name="year_range"),
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
    )


class AcademicPeriod(_TimestampedRecord, Base):
    """Periodo académico ponderado y versionado dentro de un año."""

    __tablename__ = "academic_periods"
    institution_id: Mapped[UUID] = mapped_column(primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    academic_year_id: Mapped[UUID] = mapped_column()
    name: Mapped[str] = mapped_column(Text)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    weight_percent: Mapped[Decimal] = mapped_column(Numeric())
    status: Mapped[str] = mapped_column(Text, server_default=text("'planned'"))
    version: Mapped[int] = mapped_column(Integer, server_default=text("1"))
    __table_args__ = (
        UniqueConstraint(
            "institution_id", "academic_year_id", "name", name="uq_academic_periods_year_name"
        ),
        ForeignKeyConstraint(
            ["institution_id", "academic_year_id"],
            ["academic_years.institution_id", "academic_years.id"],
            name="fk_academic_periods_year",
        ),
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint(
            "weight_percent BETWEEN 0 AND 100 AND scale(weight_percent) <= 2",
            name="weight_percent",
        ),
        CheckConstraint("status IN ('planned','open','closed','inactive')", name="status"),
        CheckConstraint("version > 0", name="version_positive"),
    )


class GradeLevel(_TimestampedRecord, Base):
    """Grado escolar ordenable dentro de la institución."""

    __tablename__ = "grade_levels"
    institution_id: Mapped[UUID] = mapped_column(ForeignKey("institutions.id"), primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    name: Mapped[str] = mapped_column(Text)
    order_index: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(Text, server_default=text("'active'"))
    __table_args__ = (
        UniqueConstraint("institution_id", "name", name="uq_grade_levels_institution_name"),
        CheckConstraint("order_index >= 0", name="order_index_nonneg"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
    )


class Group(_TimestampedRecord, Base):
    """Grupo asociado a un año, jornada y grado de la misma institución."""

    __tablename__ = "groups"
    institution_id: Mapped[UUID] = mapped_column(primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    academic_year_id: Mapped[UUID] = mapped_column()
    shift_id: Mapped[UUID] = mapped_column()
    grade_level_id: Mapped[UUID] = mapped_column()
    name: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default=text("'active'"))
    __table_args__ = (
        UniqueConstraint(
            "institution_id",
            "academic_year_id",
            "shift_id",
            "name",
            name="uq_groups_year_shift_name",
        ),
        ForeignKeyConstraint(
            ["institution_id", "academic_year_id"],
            ["academic_years.institution_id", "academic_years.id"],
            name="fk_groups_year",
        ),
        ForeignKeyConstraint(
            ["institution_id", "shift_id"],
            ["shifts.institution_id", "shifts.id"],
            name="fk_groups_shift",
        ),
        ForeignKeyConstraint(
            ["institution_id", "grade_level_id"],
            ["grade_levels.institution_id", "grade_levels.id"],
            name="fk_groups_grade_level",
        ),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        Index("groups_shift_idx", "institution_id", "shift_id"),
        Index("groups_grade_level_idx", "institution_id", "grade_level_id"),
    )


class Subject(_TimestampedRecord, Base):
    """Materia con código único por institución."""

    __tablename__ = "subjects"
    institution_id: Mapped[UUID] = mapped_column(ForeignKey("institutions.id"), primary_key=True)
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    code: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default=text("'active'"))
    __table_args__ = (
        UniqueConstraint("institution_id", "code", name="uq_subjects_institution_code"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
    )
