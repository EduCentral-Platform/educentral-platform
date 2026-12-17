"""Modelos de dominio y sanitización de metadatos de auditoría (EDU-21)."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

AuditResult = Literal["success", "denied", "error"]

_SENSITIVE_KEY_FRAGMENTS: tuple[str, ...] = (
    "password",
    "passwd",
    "secret",
    "token",
    "cookie",
    "authorization",
    "hash",
    "csrf",
    "api_key",
    "credential",
    "session",
)


@dataclass(frozen=True)
class AuditEventInput:
    """Datos mínimos para insertar un evento en ``audit_log``."""

    institution_id: UUID | None
    actor_user_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    result: AuditResult
    request_id: str
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class AuditEventRecord:
    """Evento persistido recuperado desde ``audit_log``."""

    id: UUID
    institution_id: UUID | None
    actor_user_id: UUID | None
    action: str
    entity_type: str
    entity_id: UUID | None
    result: AuditResult
    request_id: str
    metadata: dict[str, Any] | None
    created_at: datetime


@dataclass(frozen=True)
class AuditFilters:
    """Filtros y paginación para ``GET /api/v1/audit-events``."""

    limit: int = 50
    offset: int = 0
    action: str | None = None
    entity_id: UUID | None = None
    from_at: datetime | None = None
    to_at: datetime | None = None
    actor_user_id: UUID | None = None


def _is_sensitive_key(key: str) -> bool:
    normalized = key.strip().lower().replace("-", "_")
    return any(fragment in normalized for fragment in _SENSITIVE_KEY_FRAGMENTS)


def _sanitize_value(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {
            str(k): _sanitize_value(v) for k, v in value.items() if not _is_sensitive_key(str(k))
        }
    if isinstance(value, list | tuple):
        return [_sanitize_value(item) for item in value]
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if value is None or isinstance(value, bool | int | float | str):
        return value
    return str(value)


def sanitize_metadata(raw: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """Elimina recursivamente claves sensibles y normaliza valores a JSON seguro."""

    if raw is None:
        return None
    cleaned = _sanitize_value(raw)
    if not isinstance(cleaned, dict) or not cleaned:
        return None
    return cleaned
