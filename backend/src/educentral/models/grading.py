"""Entidades ORM de escalas, esquemas, componentes y registros de notas (EDU-10)."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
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
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class GradeScale(Base):
    """Escala numérica configurable de calificación por institución."""

    __tablename__ = "grade_scales"
    __table_args__ = (
        CheckConstraint(
            "min_value BETWEEN -999.99 AND 999.99 AND scale(min_value) <= 2",
            name="min_value",
        ),
        CheckConstraint(
            "max_value BETWEEN -999.99 AND 999.99 AND scale(max_value) <= 2 "
            "AND min_value < max_value",
            name="max_value",
        ),
        CheckConstraint(
            "threshold BETWEEN min_value AND max_value AND scale(threshold) <= 2",
            name="threshold",
        ),
        CheckConstraint("precision BETWEEN 0 AND 2", name="precision"),
        CheckConstraint(
            "round(min_value, precision) = min_value AND "
            "round(max_value, precision) = max_value AND "
            "round(threshold, precision) = threshold",
            name="precision_aligned",
        ),
    )

    institution_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("institutions.id"),
        primary_key=True,
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    min_value: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    max_value: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    threshold: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    precision: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class GradingScheme(Base):
    """Esquema de evaluación para un periodo y asignación docente."""

    __tablename__ = "grading_schemes"
    __table_args__ = (
        CheckConstraint("version > 0", name="version_positive"),
        UniqueConstraint(
            "institution_id",
            "period_id",
            "assignment_id",
            name="uq_grading_schemes_period_assignment",
        ),
        ForeignKeyConstraint(
            ["institution_id", "period_id"],
            ["academic_periods.institution_id", "academic_periods.id"],
            name="fk_grading_schemes_period",
        ),
        ForeignKeyConstraint(
            ["institution_id", "assignment_id"],
            ["teaching_assignments.institution_id", "teaching_assignments.id"],
            name="fk_grading_schemes_assignment",
        ),
        ForeignKeyConstraint(
            ["institution_id", "scale_id"],
            ["grade_scales.institution_id", "grade_scales.id"],
            name="fk_grading_schemes_scale",
        ),
        Index("grading_schemes_assignment_idx", "institution_id", "assignment_id"),
        Index("grading_schemes_scale_idx", "institution_id", "scale_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    period_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    assignment_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    scale_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class GradingComponent(Base):
    """Componente ponderado dentro de un esquema de calificación."""

    __tablename__ = "grading_components"
    __table_args__ = (
        CheckConstraint(
            "weight > 0 AND weight <= 100 AND scale(weight) <= 2",
            name="weight",
        ),
        CheckConstraint("position > 0", name="position_positive"),
        UniqueConstraint("institution_id", "scheme_id", "name", name="uq_grading_components_name"),
        UniqueConstraint(
            "institution_id",
            "scheme_id",
            "position",
            name="uq_grading_components_position",
        ),
        ForeignKeyConstraint(
            ["institution_id", "scheme_id"],
            ["grading_schemes.institution_id", "grading_schemes.id"],
            name="fk_grading_components_scheme",
        ),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    scheme_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    required: Mapped[bool] = mapped_column(Boolean, nullable=False)
    position: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class GradeRecord(Base):
    """Calificación individual de una matrícula en un componente. NULL = faltante."""

    __tablename__ = "grade_records"
    __table_args__ = (
        CheckConstraint(
            "value BETWEEN -999.99 AND 999.99 AND scale(value) <= 2",
            name="value",
        ),
        UniqueConstraint(
            "institution_id",
            "component_id",
            "enrollment_id",
            name="uq_grade_records_component_enrollment",
        ),
        ForeignKeyConstraint(
            ["institution_id", "component_id"],
            ["grading_components.institution_id", "grading_components.id"],
            name="fk_grade_records_component",
        ),
        ForeignKeyConstraint(
            ["institution_id", "enrollment_id"],
            ["enrollments.institution_id", "enrollments.id"],
            name="fk_grade_records_enrollment",
        ),
        ForeignKeyConstraint(
            ["institution_id", "updated_by"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_grade_records_updated_by",
        ),
        Index("grade_records_enrollment_idx", "institution_id", "enrollment_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    component_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    enrollment_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    updated_by: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
