"""Esquemas HTTP del módulo de autenticación alineados con OpenAPI 3.1 (EDU-10)."""

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from educentral.domain.auth import SessionProfile


class ErrorResponse(BaseModel):
    """Formato uniforme de error de la API."""

    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)
    request_id: str


class CsrfTokenResponse(BaseModel):
    """Respuesta de GET /api/v1/auth/csrf."""

    model_config = ConfigDict(extra="forbid")

    csrf_token: str = Field(min_length=32)


class LoginRequest(BaseModel):
    """Cuerpo de entrada de POST /api/v1/auth/login."""

    model_config = ConfigDict(extra="forbid")

    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=1, max_length=256)


class SwitchInstitutionRequest(BaseModel):
    """Cuerpo de entrada de POST /api/v1/auth/switch-institution."""

    model_config = ConfigDict(extra="forbid")

    institution_id: UUID


class MyInstitutionResponse(BaseModel):
    """Institución accesible por el usuario autenticado."""

    model_config = ConfigDict(extra="forbid")

    id: UUID
    name: str = Field(min_length=1, max_length=160)


class GrantResponse(BaseModel):
    """Permiso efectivo y alcance en la institución activa."""

    model_config = ConfigDict(extra="forbid")

    permission_code: str = Field(min_length=1, max_length=80)
    scope: Literal["institution", "assignment", "group", "own"]


class MeResponse(BaseModel):
    """Perfil de sesión, membresías, permisos efectivos y token CSRF."""

    model_config = ConfigDict(extra="forbid")

    user_id: UUID
    full_name: str = Field(min_length=1, max_length=160)
    email: EmailStr
    active_institution_id: UUID | None
    institutions: list[MyInstitutionResponse]
    permission_codes: list[str]
    csrf_token: str = Field(min_length=32)
    effective_grants: list[GrantResponse]

    @classmethod
    def from_domain(cls, profile: SessionProfile) -> "MeResponse":
        """Construye la respuesta HTTP desde el modelo de dominio."""

        return cls(
            user_id=profile.user_id,
            full_name=profile.full_name,
            email=profile.email,
            active_institution_id=profile.active_institution_id,
            institutions=[
                MyInstitutionResponse(id=item.id, name=item.name) for item in profile.institutions
            ],
            permission_codes=list(profile.permission_codes),
            csrf_token=profile.csrf_token,
            effective_grants=[
                GrantResponse(permission_code=grant.permission_code, scope=grant.scope)
                for grant in profile.effective_grants
            ],
        )
