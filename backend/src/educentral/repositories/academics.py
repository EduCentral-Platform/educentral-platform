"""Repositorio SQLAlchemy de configuración académica (HU-005 / EDU-18)."""

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.models.academics import (
    AcademicPeriod,
    AcademicYear,
    GradeLevel,
    Group,
    Subject,
)
from educentral.models.organization import Campus, Shift
from educentral.models.students import Enrollment


class AcademicRepository:
    """Acceso multiinstitucional a catálogos académicos y periodos."""

    def __init__(self, db: Session, institution_id: UUID) -> None:
        self._db = db
        self.institution_id = institution_id
        set_tenant_context(db, institution_id)

    def add(self, record):
        self._db.add(record)
        return record

    def _count(self, stmt) -> int:
        return int(self._db.scalar(stmt) or 0)

    def list_academic_years(self, *, limit: int, offset: int) -> tuple[list[AcademicYear], int]:
        where = AcademicYear.institution_id == self.institution_id
        total = self._count(select(func.count()).select_from(AcademicYear).where(where))
        if total == 0:
            return [], 0
        stmt = (
            select(AcademicYear)
            .where(where)
            .order_by(AcademicYear.year.desc(), AcademicYear.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_academic_year(self, year_id: UUID, *, for_update: bool = False) -> AcademicYear | None:
        stmt = select(AcademicYear).where(
            AcademicYear.institution_id == self.institution_id,
            AcademicYear.id == year_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_grade_levels(self, *, limit: int, offset: int) -> tuple[list[GradeLevel], int]:
        where = GradeLevel.institution_id == self.institution_id
        total = self._count(select(func.count()).select_from(GradeLevel).where(where))
        if total == 0:
            return [], 0
        stmt = (
            select(GradeLevel)
            .where(where)
            .order_by(GradeLevel.order_index.asc(), GradeLevel.name.asc(), GradeLevel.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_grade_level(self, grade_id: UUID, *, for_update: bool = False) -> GradeLevel | None:
        stmt = select(GradeLevel).where(
            GradeLevel.institution_id == self.institution_id,
            GradeLevel.id == grade_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_groups(
        self,
        *,
        academic_year_id: UUID | None = None,
        shift_id: UUID | None = None,
        campus_id: UUID | None = None,
        limit: int,
        offset: int,
    ) -> tuple[list[Group], int]:
        conditions = [Group.institution_id == self.institution_id]
        if academic_year_id is not None:
            conditions.append(Group.academic_year_id == academic_year_id)
        if shift_id is not None:
            conditions.append(Group.shift_id == shift_id)
        if campus_id is not None:
            conditions.append(Shift.campus_id == campus_id)

        join_shift = (Shift.institution_id == Group.institution_id) & (Shift.id == Group.shift_id)

        count_stmt = select(func.count()).select_from(Group)
        stmt = select(Group)
        if campus_id is not None:
            count_stmt = count_stmt.join(Shift, join_shift)
            stmt = stmt.join(Shift, join_shift)

        total = self._count(count_stmt.where(*conditions))
        if total == 0:
            return [], 0
        stmt = (
            stmt.where(*conditions)
            .order_by(Group.name.asc(), Group.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_group(self, group_id: UUID, *, for_update: bool = False) -> Group | None:
        stmt = select(Group).where(
            Group.institution_id == self.institution_id,
            Group.id == group_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_subjects(self, *, limit: int, offset: int) -> tuple[list[Subject], int]:
        where = Subject.institution_id == self.institution_id
        total = self._count(select(func.count()).select_from(Subject).where(where))
        if total == 0:
            return [], 0
        stmt = (
            select(Subject)
            .where(where)
            .order_by(Subject.name.asc(), Subject.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_subject(self, subject_id: UUID, *, for_update: bool = False) -> Subject | None:
        stmt = select(Subject).where(
            Subject.institution_id == self.institution_id,
            Subject.id == subject_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_periods(
        self,
        *,
        academic_year_id: UUID | None = None,
        status: str | None = None,
        limit: int,
        offset: int,
    ) -> tuple[list[AcademicPeriod], int]:
        conditions = [AcademicPeriod.institution_id == self.institution_id]
        if academic_year_id is not None:
            conditions.append(AcademicPeriod.academic_year_id == academic_year_id)
        if status is not None:
            conditions.append(AcademicPeriod.status == status)

        total = self._count(select(func.count()).select_from(AcademicPeriod).where(*conditions))
        if total == 0:
            return [], 0
        stmt = (
            select(AcademicPeriod)
            .where(*conditions)
            .order_by(AcademicPeriod.start_date.asc(), AcademicPeriod.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_period(self, period_id: UUID, *, for_update: bool = False) -> AcademicPeriod | None:
        stmt = select(AcademicPeriod).where(
            AcademicPeriod.institution_id == self.institution_id,
            AcademicPeriod.id == period_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_periods_for_year(self, year_id: UUID) -> list[AcademicPeriod]:
        stmt = (
            select(AcademicPeriod)
            .where(
                AcademicPeriod.institution_id == self.institution_id,
                AcademicPeriod.academic_year_id == year_id,
            )
            .order_by(AcademicPeriod.id.asc())
        )
        return list(self._db.scalars(stmt).all())

    def get_shift(self, shift_id: UUID) -> Shift | None:
        return self._db.scalar(
            select(Shift).where(
                Shift.institution_id == self.institution_id,
                Shift.id == shift_id,
            )
        )

    def get_campus(self, campus_id: UUID) -> Campus | None:
        return self._db.scalar(
            select(Campus).where(
                Campus.institution_id == self.institution_id,
                Campus.id == campus_id,
            )
        )

    def count_active_groups_for_year(self, year_id: UUID) -> int:
        return self._count(
            select(func.count())
            .select_from(Group)
            .where(
                Group.institution_id == self.institution_id,
                Group.academic_year_id == year_id,
                Group.status == "active",
            )
        )

    def count_non_inactive_periods_for_year(self, year_id: UUID) -> int:
        return self._count(
            select(func.count())
            .select_from(AcademicPeriod)
            .where(
                AcademicPeriod.institution_id == self.institution_id,
                AcademicPeriod.academic_year_id == year_id,
                AcademicPeriod.status != "inactive",
            )
        )

    def count_active_groups_for_grade(self, grade_id: UUID) -> int:
        return self._count(
            select(func.count())
            .select_from(Group)
            .where(
                Group.institution_id == self.institution_id,
                Group.grade_level_id == grade_id,
                Group.status == "active",
            )
        )

    def count_active_enrollments_for_group(self, group_id: UUID) -> int:
        return self._count(
            select(func.count())
            .select_from(Enrollment)
            .where(
                Enrollment.institution_id == self.institution_id,
                Enrollment.group_id == group_id,
                Enrollment.status == "active",
            )
        )

    def count_periods_outside_year(self, year_id: UUID, start_date, end_date) -> int:
        return self._count(
            select(func.count())
            .select_from(AcademicPeriod)
            .where(
                AcademicPeriod.institution_id == self.institution_id,
                AcademicPeriod.academic_year_id == year_id,
                or_(
                    AcademicPeriod.start_date < start_date,
                    AcademicPeriod.end_date > end_date,
                ),
            )
        )
