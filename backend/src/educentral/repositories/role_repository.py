from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from educentral.models.identity import Permission, Role, RolePermission


class RoleRepository:
    def __init__(self, db: Session, institution_id: UUID) -> None:
        self.db = db
        self.institution_id = institution_id

    def list_roles(self):
        return self.db.scalars(
            select(Role).where(Role.institution_id == self.institution_id).order_by(Role.name)
        )

    def get_role_for_update(self, role_id: UUID) -> Role | None:
        return self.db.scalar(
            select(Role)
            .where(Role.institution_id == self.institution_id, Role.id == role_id)
            .with_for_update()
        )

    def grants(self, role_id: UUID):
        return self.db.scalars(
            select(RolePermission)
            .where(
                RolePermission.institution_id == self.institution_id,
                RolePermission.role_id == role_id,
            )
            .order_by(RolePermission.permission_code, RolePermission.scope)
        )

    def catalog(self):
        return self.db.scalars(select(Permission).order_by(Permission.code))
