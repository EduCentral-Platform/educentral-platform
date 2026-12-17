"""Entidades ORM académicas y de matrícula canónicas de EDU-10.

Se definen aquí conforme a ``static/edu10/modelo-oltp.sql`` para que HU-013 (EDU-27)
y las historias posteriores (HU-005..HU-017) compartan un único modelo consistente.
"""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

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
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class AcademicYear(Base):
    """Año lectivo institucional."""

    __tablename__ = "academic_years"
    __table_args__ = (
        CheckConstraint("year BETWEEN 1900 AND 9999", name="year_range"),
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        UniqueConstraint("institution_id", "year", name="uq_academic_years_institution_year"),
        ExcludeConstraint(
            (text("institution_id"), "="),
            (text("daterange(start_date, end_date, '[]')"), "&&"),
            using="gist",
            name="ex_academic_years_overlap",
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
    year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class AcademicPeriod(Base):
    """Periodo académico dentro de un año lectivo."""

    __tablename__ = "academic_periods"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint(
            "weight_percent BETWEEN 0 AND 100 AND scale(weight_percent) <= 2",
            name="weight_percent",
        ),
        CheckConstraint("status IN ('planned','open','closed','inactive')", name="status"),
        CheckConstraint("version > 0", name="version_positive"),
        UniqueConstraint(
            "institution_id",
            "academic_year_id",
            "name",
            name="uq_academic_periods_year_name",
        ),
        ForeignKeyConstraint(
            ["institution_id", "academic_year_id"],
            ["academic_years.institution_id", "academic_years.id"],
            name="fk_academic_periods_year",
        ),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    academic_year_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    weight_percent: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="planned",
        server_default=text("'planned'"),
    )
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


class GradeLevel(Base):
    """Grado escolar institucional (ej. 7.°)."""

    __tablename__ = "grade_levels"
    __table_args__ = (
        CheckConstraint("order_index >= 0", name="order_index_nonneg"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        UniqueConstraint("institution_id", "name", name="uq_grade_levels_institution_name"),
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
    order_index: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class Group(Base):
    """Grupo académico asociado a año, jornada y grado."""

    __tablename__ = "groups"
    __table_args__ = (
        CheckConstraint("status IN ('active','inactive')", name="status"),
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
        Index("groups_shift_idx", "institution_id", "shift_id"),
        Index("groups_grade_level_idx", "institution_id", "grade_level_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    academic_year_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    shift_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    grade_level_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class Subject(Base):
    """Materia o asignatura institucional."""

    __tablename__ = "subjects"
    __table_args__ = (
        CheckConstraint("status IN ('active','inactive')", name="status"),
        UniqueConstraint("institution_id", "code", name="uq_subjects_institution_code"),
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
    code: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class Student(Base):
    """Estudiante matriculable dentro de una institución."""

    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("status IN ('active','inactive','graduated')", name="status"),
        UniqueConstraint(
            "institution_id",
            "external_id",
            name="uq_students_institution_external_id",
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
    external_id: Mapped[str] = mapped_column(Text, nullable=False)
    first_name: Mapped[str] = mapped_column(Text, nullable=False)
    last_name: Mapped[str] = mapped_column(Text, nullable=False)
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class Enrollment(Base):
    """Matrícula vigente de un estudiante en un grupo con intervalo civil."""

    __tablename__ = "enrollments"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint("status IN ('active','withdrawn','completed')", name="status"),
        CheckConstraint("status = 'active' OR end_date IS NOT NULL", name="end_date_required"),
        UniqueConstraint(
            "institution_id",
            "student_id",
            "group_id",
            "start_date",
            name="uq_enrollments_student_group_start",
        ),
        ForeignKeyConstraint(
            ["institution_id", "student_id"],
            ["students.institution_id", "students.id"],
            name="fk_enrollments_student",
        ),
        ForeignKeyConstraint(
            ["institution_id", "group_id"],
            ["groups.institution_id", "groups.id"],
            name="fk_enrollments_group",
        ),
        Index("enrollments_group_date_idx", "institution_id", "group_id", "start_date", "id"),
        Index("enrollments_student_idx", "institution_id", "student_id", "start_date"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    student_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    group_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class TeachingAssignment(Base):
    """Asignación docente a un grupo y materia en un rango de fechas."""

    __tablename__ = "teaching_assignments"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_order"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        CheckConstraint("status = 'active' OR end_date IS NOT NULL", name="end_date_required"),
        UniqueConstraint(
            "institution_id",
            "group_id",
            "subject_id",
            "start_date",
            name="uq_teaching_assignments_group_subject_start",
        ),
        ForeignKeyConstraint(
            ["institution_id", "teacher_membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_teaching_assignments_teacher",
        ),
        ForeignKeyConstraint(
            ["institution_id", "group_id"],
            ["groups.institution_id", "groups.id"],
            name="fk_teaching_assignments_group",
        ),
        ForeignKeyConstraint(
            ["institution_id", "subject_id"],
            ["subjects.institution_id", "subjects.id"],
            name="fk_teaching_assignments_subject",
        ),
        Index(
            "teaching_assignments_teacher_idx",
            "institution_id",
            "teacher_membership_id",
            "start_date",
        ),
        Index("teaching_assignments_subject_idx", "institution_id", "subject_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    teacher_membership_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    group_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    subject_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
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


class GroupDirector(Base):
    """Dirección de grupo vigente para una membresía."""

    __tablename__ = "group_directors"
    __table_args__ = (
        CheckConstraint("end_date >= start_date", name="date_order"),
        ForeignKeyConstraint(
            ["institution_id", "group_id"],
            ["groups.institution_id", "groups.id"],
            name="fk_group_directors_group",
        ),
        ForeignKeyConstraint(
            ["institution_id", "membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_group_directors_membership",
        ),
        Index(
            "group_directors_membership_idx",
            "institution_id",
            "membership_id",
            "start_date",
        ),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    group_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    membership_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    start_date: Mapped[date] = mapped_column(Date, primary_key=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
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
