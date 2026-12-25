"""Repositorio SQLAlchemy para institución, sedes y jornadas (EDU-15)."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.models.identity import Institution
from educentral.models.organization import Campus, Shift


class OrganizationRepository:
    """Acceso a datos multiinstitucional para configuración, sedes y jornadas."""

    def __init__(self, db: Session, institution_id: UUID) -> None:
        self._db = db
        self.institution_id = institution_id
        set_tenant_context(db, institution_id)

    def get_institution(self, *, for_update: bool = False) -> Institution | None:
        """Obtiene la institución activa de la sesión."""

        stmt = select(Institution).where(Institution.id == self.institution_id)
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def list_campuses(
        self,
        *,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Campus], int]:
        """Lista sedes de la institución activa ordenadas por nombre e ID."""

        conditions = [Campus.institution_id == self.institution_id]
        if status is not None:
            conditions.append(Campus.status == status)

        total = int(self._db.scalar(select(func.count(Campus.id)).where(*conditions)) or 0)
        if total == 0:
            return [], 0

        stmt = (
            select(Campus)
            .where(*conditions)
            .order_by(Campus.name.asc(), Campus.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_campus(self, campus_id: UUID, *, for_update: bool = False) -> Campus | None:
        """Obtiene una sede perteneciente a la institución activa."""

        stmt = select(Campus).where(
            Campus.institution_id == self.institution_id,
            Campus.id == campus_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def add_campus(self, campus: Campus) -> Campus:
        """Inserta una nueva sede y hace flush."""

        self._db.add(campus)
        self._db.flush()
        return campus

    def list_shifts(
        self,
        *,
        campus_id: UUID | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Shift], int]:
        """Lista jornadas de la institución activa ordenadas por hora de inicio."""

        conditions = [Shift.institution_id == self.institution_id]
        if campus_id is not None:
            conditions.append(Shift.campus_id == campus_id)
        if status is not None:
            conditions.append(Shift.status == status)

        total = int(self._db.scalar(select(func.count(Shift.id)).where(*conditions)) or 0)
        if total == 0:
            return [], 0

        stmt = (
            select(Shift)
            .where(*conditions)
            .order_by(Shift.start_time.asc(), Shift.name.asc(), Shift.id.asc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._db.scalars(stmt).all()), total

    def get_shift(self, shift_id: UUID, *, for_update: bool = False) -> Shift | None:
        """Obtiene una jornada perteneciente a la institución activa."""

        stmt = select(Shift).where(
            Shift.institution_id == self.institution_id,
            Shift.id == shift_id,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self._db.scalar(stmt)

    def add_shift(self, shift: Shift) -> Shift:
        """Inserta una nueva jornada y hace flush."""

        self._db.add(shift)
        self._db.flush()
        return shift
