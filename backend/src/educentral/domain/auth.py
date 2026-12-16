"""Reglas de dominio y modelos puros para autenticación y contexto de sesión."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

ACTIVE_STATUS = "active"


@dataclass(frozen=True)
class InstitutionSummary:
    """Resumen mínimo de una institución con membresía activa."""

    id: UUID
    name: str


@dataclass(frozen=True)
class EffectiveGrant:
    """Permiso efectivo con su alcance explícito."""

    permission_code: str
    scope: str


@dataclass(frozen=True)
class SessionProfile:
    """Contexto completo de la sesión autenticada (contrato Me)."""

    user_id: UUID
    full_name: str
    email: str
    active_institution_id: UUID | None
    institutions: tuple[InstitutionSummary, ...]
    permission_codes: tuple[str, ...]
    csrf_token: str
    effective_grants: tuple[EffectiveGrant, ...]


@dataclass(frozen=True)
class IssuedSession:
    """Resultado de crear o rotar una sesión opaca en servidor."""

    session_token: str
    profile: SessionProfile


@dataclass(frozen=True)
class IssuedPreauthCsrf:
    """Resultado de emitir un token CSRF previo al inicio de sesión."""

    csrf_token: str
    preauth_cookie: str | None


def is_account_active(status: str) -> bool:
    """Una cuenta solo puede autenticarse si su estado es exactamente active."""

    return status == ACTIVE_STATUS


def is_session_live(*, expires_at: datetime, revoked_at: datetime | None, now: datetime) -> bool:
    """Verifica que una sesión no esté revocada ni expirada."""

    return revoked_at is None and expires_at > now


def select_initial_institution_id(
    institutions: tuple[InstitutionSummary, ...],
) -> UUID | None:
    """Selecciona de forma determinista la institución inicial cuando hay membresías activas."""

    if not institutions:
        return None
    return institutions[0].id


def extract_unique_permission_codes(
    grants: tuple[EffectiveGrant, ...],
) -> tuple[str, ...]:
    """Devuelve la lista ordenada y sin duplicados de códigos de permiso."""

    return tuple(sorted({grant.permission_code for grant in grants}))
