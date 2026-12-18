from datetime import date, datetime
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class InstitutionalRecord:
    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    institution_id: Mapped[UUID] = mapped_column(ForeignKey("institutions.id"))
    status: Mapped[str] = mapped_column(Text, server_default="active")


class StudentGroup(InstitutionalRecord, Base):
    __tablename__ = "student_groups"
    name: Mapped[str] = mapped_column(Text)
    __table_args__ = (
        UniqueConstraint("institution_id", "id"),
        CheckConstraint("btrim(name)<>''", name="name"),
        CheckConstraint("status in ('active','inactive')", name="status"),
    )


class Student(InstitutionalRecord, Base):
    __tablename__ = "students"
    external_id: Mapped[str] = mapped_column(Text)
    birth_date: Mapped[date | None]
    first_name: Mapped[str] = mapped_column(Text)
    last_name: Mapped[str] = mapped_column(Text)
    __table_args__ = (
        UniqueConstraint("institution_id", "id"),
        UniqueConstraint("institution_id", "external_id", name="uq_students_external"),
        CheckConstraint("status in ('active','inactive','graduated')", name="status"),
        *(
            CheckConstraint(
                f"char_length({field}) BETWEEN 1 AND {60 if field == 'external_id' else 160} AND "
                f"{field} !~ '^[[:space:]]|[[:space:]]$'",
                name=field,
            )
            for field in ("external_id", "first_name", "last_name")
        ),
    )


class EnrollmentFields:
    student_id: Mapped[UUID]
    group_id: Mapped[UUID]
    start_date: Mapped[date]
    end_date: Mapped[date | None]


class Enrollment(EnrollmentFields, InstitutionalRecord, Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("institution_id", "student_id", "id"),
        ForeignKeyConstraint(
            ["institution_id", "student_id"], ["students.institution_id", "students.id"]
        ),
        ForeignKeyConstraint(
            ["institution_id", "group_id"], ["student_groups.institution_id", "student_groups.id"]
        ),
        UniqueConstraint("institution_id", "id", name="uq_enrollments_identity"),
        CheckConstraint("status='active' OR end_date IS NOT NULL", name="closed"),
        CheckConstraint("end_date>=start_date", name="dates"),
        CheckConstraint("status in ('active','withdrawn','completed')", name="status"),
    )


class EnrollmentHistory(EnrollmentFields, Base):
    __tablename__ = "enrollment_history"
    history_id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    institution_id: Mapped[UUID]
    id: Mapped[UUID]
    status: Mapped[str] = mapped_column(Text)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        ForeignKeyConstraint(
            ["institution_id", "student_id", "id"],
            ["enrollments.institution_id", "enrollments.student_id", "enrollments.id"],
        ),
        ForeignKeyConstraint(
            ["institution_id", "group_id"], ["student_groups.institution_id", "student_groups.id"]
        ),
        Index("ix_edu19_timeline", "institution_id", "student_id", "changed_at", "history_id"),
    )
