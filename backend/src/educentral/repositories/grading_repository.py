"""Repositorio SQLAlchemy para consultar esquemas, elegibilidad y notas (HU-013)."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.domain.grading import ComponentSpec, DateWindow
from educentral.models.academics import (
    AcademicPeriod,
    Enrollment,
    GroupDirector,
    Student,
    TeachingAssignment,
)
from educentral.models.grading import (
    GradeRecord,
    GradeScale,
    GradingComponent,
    GradingScheme,
)
from educentral.models.identity import Membership


@dataclass(frozen=True)
class SchemeContext:
    """Metadatos mínimos de un esquema de calificación para autorizar y calcular."""

    scheme_id: UUID
    institution_id: UUID
    version: int
    precision: int
    period_start: date
    period_end: date
    assignment_id: UUID
    assignment_start: date
    assignment_end: date | None
    group_id: UUID
    teacher_membership_id: UUID


class GradingReadRepository(Protocol):
    """Contrato de lectura del módulo de resultados (facilita pruebas desacopladas)."""

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None: ...

    def get_scheme_context(self, scheme_id: UUID) -> SchemeContext | None: ...

    def is_group_director_in_window(
        self,
        *,
        membership_id: UUID,
        group_id: UUID,
        window: DateWindow,
    ) -> bool: ...

    def list_components(self, scheme_id: UUID) -> tuple[ComponentSpec, ...]: ...

    def list_eligible_enrollment_ids(
        self,
        *,
        group_id: UUID,
        window: DateWindow,
        limit: int,
        offset: int,
    ) -> tuple[tuple[UUID, ...], int]: ...

    def get_grades_for_enrollments(
        self,
        *,
        component_ids: Sequence[UUID],
        enrollment_ids: Sequence[UUID],
    ) -> dict[UUID, dict[UUID, Decimal | None]]: ...


class GradingRepository:
    """Implementación PostgreSQL del repositorio de resultados con aislamiento tenant."""

    def __init__(self, db: Session, institution_id: UUID) -> None:
        self._db = db
        self._institution_id = institution_id
        set_tenant_context(db, institution_id)

    def get_active_membership_id(self, *, user_id: UUID) -> UUID | None:
        """Devuelve el ID de la membresía activa del usuario en la institución actual."""

        stmt = select(Membership.id).where(
            Membership.institution_id == self._institution_id,
            Membership.user_id == user_id,
            Membership.status == "active",
        )
        return self._db.scalar(stmt)

    def get_scheme_context(self, scheme_id: UUID) -> SchemeContext | None:
        """Carga el esquema con su escala, periodo y asignación dentro del tenant."""

        stmt = (
            select(
                GradingScheme.id.label("scheme_id"),
                GradingScheme.institution_id,
                GradingScheme.version,
                GradeScale.precision,
                AcademicPeriod.start_date.label("period_start"),
                AcademicPeriod.end_date.label("period_end"),
                TeachingAssignment.id.label("assignment_id"),
                TeachingAssignment.start_date.label("assignment_start"),
                TeachingAssignment.end_date.label("assignment_end"),
                TeachingAssignment.group_id,
                TeachingAssignment.teacher_membership_id,
            )
            .join(
                GradeScale,
                (GradeScale.institution_id == GradingScheme.institution_id)
                & (GradeScale.id == GradingScheme.scale_id),
            )
            .join(
                AcademicPeriod,
                (AcademicPeriod.institution_id == GradingScheme.institution_id)
                & (AcademicPeriod.id == GradingScheme.period_id),
            )
            .join(
                TeachingAssignment,
                (TeachingAssignment.institution_id == GradingScheme.institution_id)
                & (TeachingAssignment.id == GradingScheme.assignment_id),
            )
            .where(
                GradingScheme.institution_id == self._institution_id,
                GradingScheme.id == scheme_id,
            )
        )
        row = self._db.execute(stmt).one_or_none()
        if row is None:
            return None
        return SchemeContext(
            scheme_id=row.scheme_id,
            institution_id=row.institution_id,
            version=row.version,
            precision=row.precision,
            period_start=row.period_start,
            period_end=row.period_end,
            assignment_id=row.assignment_id,
            assignment_start=row.assignment_start,
            assignment_end=row.assignment_end,
            group_id=row.group_id,
            teacher_membership_id=row.teacher_membership_id,
        )

    def is_group_director_in_window(
        self,
        *,
        membership_id: UUID,
        group_id: UUID,
        window: DateWindow,
    ) -> bool:
        """Indica si la membresía dirige el grupo durante la ventana del periodo."""

        stmt = (
            select(GroupDirector.group_id)
            .where(
                GroupDirector.institution_id == self._institution_id,
                GroupDirector.membership_id == membership_id,
                GroupDirector.group_id == group_id,
                GroupDirector.start_date <= window.end,
                or_(
                    GroupDirector.end_date.is_(None),
                    GroupDirector.end_date >= window.start,
                ),
            )
            .limit(1)
        )
        return self._db.scalar(stmt) is not None

    def list_components(self, scheme_id: UUID) -> tuple[ComponentSpec, ...]:
        """Devuelve los componentes del esquema ordenados por posición y desempate ID."""

        stmt = (
            select(
                GradingComponent.id,
                GradingComponent.weight,
                GradingComponent.required,
                GradingComponent.position,
            )
            .where(
                GradingComponent.institution_id == self._institution_id,
                GradingComponent.scheme_id == scheme_id,
            )
            .order_by(GradingComponent.position.asc(), GradingComponent.id.asc())
        )
        rows = self._db.execute(stmt).all()
        return tuple(
            ComponentSpec(
                id=row.id,
                weight=Decimal(row.weight),
                required=row.required,
                position=row.position,
            )
            for row in rows
        )

    def list_eligible_enrollment_ids(
        self,
        *,
        group_id: UUID,
        window: DateWindow,
        limit: int,
        offset: int,
    ) -> tuple[tuple[UUID, ...], int]:
        """Pagina matrículas elegibles con orden estable por apellido, nombre e ID."""

        base_filter = (
            Enrollment.institution_id == self._institution_id,
            Enrollment.group_id == group_id,
            Enrollment.start_date <= window.end,
            or_(Enrollment.end_date.is_(None), Enrollment.end_date >= window.start),
        )

        total_stmt = select(func.count(Enrollment.id)).where(*base_filter)
        total = int(self._db.scalar(total_stmt) or 0)
        if total == 0:
            return (), 0

        items_stmt = (
            select(Enrollment.id)
            .join(
                Student,
                (Student.institution_id == Enrollment.institution_id)
                & (Student.id == Enrollment.student_id),
            )
            .where(*base_filter)
            .order_by(
                Student.last_name.asc(),
                Student.first_name.asc(),
                Enrollment.start_date.asc(),
                Enrollment.id.asc(),
            )
            .limit(limit)
            .offset(offset)
        )
        enrollment_ids = tuple(self._db.scalars(items_stmt).all())
        return enrollment_ids, total

    def get_grades_for_enrollments(
        self,
        *,
        component_ids: Sequence[UUID],
        enrollment_ids: Sequence[UUID],
    ) -> dict[UUID, dict[UUID, Decimal | None]]:
        """Carga en bloque las notas de las matrículas de la página actual."""

        if not component_ids or not enrollment_ids:
            return {}

        stmt = select(
            GradeRecord.enrollment_id,
            GradeRecord.component_id,
            GradeRecord.value,
        ).where(
            GradeRecord.institution_id == self._institution_id,
            GradeRecord.component_id.in_(component_ids),
            GradeRecord.enrollment_id.in_(enrollment_ids),
        )
        grades: dict[UUID, dict[UUID, Decimal | None]] = {}
        for row in self._db.execute(stmt).all():
            bucket = grades.setdefault(row.enrollment_id, {})
            bucket[row.component_id] = Decimal(row.value) if row.value is not None else None
        return grades
