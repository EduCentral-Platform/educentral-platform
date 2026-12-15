from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from educentral.api.deps import CSRF_HEADER_NAME, get_app_settings, get_auth_service, get_db
from educentral.api.schemas.roles import PermissionView, RoleInput, RoleView
from educentral.config import Settings
from educentral.core.errors import AppError
from educentral.core.security import constant_time_equals
from educentral.services.auth_service import AuthService
from educentral.services.role_service import RoleService

router = APIRouter(tags=["roles"])


def get_role_service(
    request: Request,
    auth: Annotated[AuthService, Depends(get_auth_service)],
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_app_settings)],
) -> RoleService:
    actor = auth.get_me(session_token=request.cookies.get(settings.session_cookie_name))
    if request.method != "GET":
        csrf = request.headers.get(CSRF_HEADER_NAME, "")
        if not constant_time_equals(csrf.encode(), actor.csrf_token.encode()):
            raise AppError(status_code=403, code="CSRF_INVALID", message="Token CSRF inválido.")
    return RoleService(db, actor)


Roles = Annotated[RoleService, Depends(get_role_service)]


@router.get("/roles")
def list_roles(service: Roles) -> list[RoleView]:
    return service.list_roles()


@router.get("/permissions")
def list_permissions(service: Roles) -> list[PermissionView]:
    return service.catalog()


@router.post("/roles", status_code=201)
def create_role(data: RoleInput, service: Roles) -> RoleView:
    return service.save(data)


@router.put("/roles/{role_id}")
def update_role(role_id: UUID, data: RoleInput, service: Roles) -> RoleView:
    return service.save(data, role_id)


@router.post("/roles/{role_id}/deactivate")
def deactivate_role(role_id: UUID, service: Roles) -> RoleView:
    return service.deactivate(role_id)
