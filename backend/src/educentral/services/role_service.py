from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from educentral.api.schemas.roles import Grant, PermissionView, RoleInput, RoleView
from educentral.core.errors import AppError
from educentral.database import set_tenant_context
from educentral.domain.auth import SessionProfile
from educentral.models.identity import Role, RolePermission
from educentral.repositories.role_repository import RoleRepository


def forbidden() -> AppError:
    return AppError(
        status_code=403, code="ROLE_FORBIDDEN", message="Operación de roles no permitida."
    )


class RoleService:
    def __init__(self, db: Session, actor: SessionProfile) -> None:
        institution_id = actor.active_institution_id
        self.effective = {(g.permission_code, g.scope) for g in actor.effective_grants}
        if institution_id is None or ("roles.manage", "institution") not in self.effective:
            raise forbidden()
        set_tenant_context(db, institution_id)
        self.db = db
        self.repo = RoleRepository(db, institution_id)

    def _view(self, role: Role) -> RoleView:
        return RoleView(
            id=role.id,
            name=role.name,
            is_system=role.is_system,
            status=role.status,
            grants=[
                Grant.model_validate(g, from_attributes=True) for g in self.repo.grants(role.id)
            ],
        )

    def list_roles(self) -> list[RoleView]:
        return [self._view(role) for role in self.repo.list_roles()]

    def catalog(self) -> list[PermissionView]:
        return [PermissionView.model_validate(p, from_attributes=True) for p in self.repo.catalog()]

    def _check_grants(self, grants: set[tuple[str, str]]) -> None:
        catalog = {p.code: p.delegable for p in self.repo.catalog()}
        for code, scope in grants:
            if code not in catalog:
                raise AppError(
                    status_code=422, code="UNKNOWN_PERMISSION", message="Permiso desconocido."
                )
            if not catalog[code] or (
                (code, scope) not in self.effective and (code, "institution") not in self.effective
            ):
                raise forbidden()

    def _editable(self, role_id: UUID) -> Role:
        role = self.repo.get_role_for_update(role_id)
        if role is None:
            raise AppError(status_code=404, code="ROLE_NOT_FOUND", message="Rol no encontrado.")
        if role.is_system:
            raise forbidden()
        return role

    def save(self, data: RoleInput, role_id: UUID | None = None) -> RoleView:
        requested = {(g.permission_code, g.scope) for g in data.grants}
        self._check_grants(requested)
        try:
            if role_id is None:
                role = Role(
                    institution_id=self.repo.institution_id, name=data.name, status="active"
                )
                self.db.add(role)
                self.db.flush()
                previous = {}
            else:
                role = self._editable(role_id)
                if role.status != "active":
                    raise AppError(
                        status_code=409, code="ROLE_INACTIVE", message="El rol está inactivo."
                    )
                previous = {(g.permission_code, g.scope): g for g in self.repo.grants(role.id)}
                self._check_grants(set(previous))
                role.name = data.name

            for key in previous.keys() - requested:
                self.db.delete(previous[key])
            for code, scope in requested - previous.keys():
                self.db.add(
                    RolePermission(
                        institution_id=role.institution_id,
                        role_id=role.id,
                        permission_code=code,
                        scope=scope,
                    )
                )
            self.db.flush()
            result = self._view(role)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            if getattr(exc.orig, "sqlstate", None) != "23505":
                raise
            raise AppError(
                status_code=409, code="ROLE_CONFLICT", message="Ya existe un rol con ese nombre."
            ) from exc
        return result

    def deactivate(self, role_id: UUID) -> RoleView:
        role = self._editable(role_id)
        self._check_grants({(g.permission_code, g.scope) for g in self.repo.grants(role.id)})
        role.status = "inactive"
        result = self._view(role)
        self.db.commit()
        return result
