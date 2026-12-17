"""Contexto multiinstitución y helpers de autorización por alcance (EDU-21)."""

from collections.abc import Iterable
from dataclasses import dataclass
from uuid import UUID

from educentral.core.errors import AppError
from educentral.domain.auth import SessionProfile


def forbidden_error(message: str = "La operación supera tus permisos.") -> AppError:
    """Error estándar 403 FORBIDDEN según contrato OpenAPI."""

    return AppError(status_code=403, code="FORBIDDEN", message=message)


def not_found_error(message: str = "El recurso no está disponible.") -> AppError:
    """Error estándar 404 NOT_FOUND usado también para ocultar recursos de otro tenant."""

    return AppError(status_code=404, code="NOT_FOUND", message=message)


@dataclass(frozen=True)
class TenantContext:
    """Contexto inmutable del actor autenticado y su institución activa."""

    actor: SessionProfile
    institution_id: UUID
    grants: frozenset[tuple[str, str]]

    @classmethod
    def from_actor(cls, actor: SessionProfile) -> "TenantContext":
        """Construye el contexto validando que el actor tenga institución activa."""

        if actor.active_institution_id is None:
            raise AppError(
                status_code=403,
                code="INSTITUTION_REQUIRED",
                message="Selecciona una institución activa.",
            )
        return cls(
            actor=actor,
            institution_id=actor.active_institution_id,
            grants=frozenset((g.permission_code, g.scope) for g in actor.effective_grants),
        )

    def scopes_for(self, permission_code: str) -> set[str]:
        """Devuelve los alcances efectivos concedidos para un permiso."""

        return {scope for code, scope in self.grants if code == permission_code}

    def has_permission(
        self,
        permission_code: str,
        *,
        allowed_scopes: Iterable[str] | None = None,
    ) -> bool:
        """Indica si el actor cuenta con el permiso dentro de los alcances permitidos."""

        granted = self.scopes_for(permission_code)
        if not granted:
            return False
        if allowed_scopes is None:
            return True
        return bool(granted.intersection(allowed_scopes))

    def require_permission(
        self,
        permission_code: str,
        *,
        allowed_scopes: Iterable[str] | None = None,
    ) -> set[str]:
        """Exige el permiso y devuelve los alcances coincidentes, o lanza 403 FORBIDDEN."""

        granted = self.scopes_for(permission_code)
        matched = granted if allowed_scopes is None else granted.intersection(allowed_scopes)
        if not matched:
            raise forbidden_error()
        return matched

    def ensure_same_tenant(self, resource_institution_id: UUID | None) -> None:
        """Bloquea accesos cruzados entre instituciones devolviendo 404 NOT_FOUND."""

        if resource_institution_id != self.institution_id:
            raise not_found_error()
