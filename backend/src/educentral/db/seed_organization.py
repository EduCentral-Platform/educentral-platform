"""Catálogos de demostración de EDU-15. La transacción pertenece al llamador."""

from datetime import time
from uuid import UUID, uuid5

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.models import Campus, Shift


def seed_organization(db: Session, institution_id: UUID) -> None:
    set_tenant_context(db, institution_id)
    campus_id = uuid5(institution_id, "campus:principal")
    db.execute(
        insert(Campus)
        .values(
            id=campus_id,
            institution_id=institution_id,
            name="Principal",
            address="Calle 10 # 20-30",
        )
        .on_conflict_do_nothing(index_elements=["id"])
    )
    for name, start, end in (("Mañana", time(7), time(12)), ("Tarde", time(13), time(18))):
        db.execute(
            insert(Shift)
            .values(
                id=uuid5(campus_id, name),
                institution_id=institution_id,
                campus_id=campus_id,
                name=name,
                start_time=start,
                end_time=end,
            )
            .on_conflict_do_nothing(index_elements=["id"])
        )
