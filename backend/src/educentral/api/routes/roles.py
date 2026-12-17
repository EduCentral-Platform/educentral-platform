"""Router HTTP de roles institucionales integrado con tenancy y auditoría (EDU-21)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from educentral.api.deps import get_audit_service, get_db, get_tenant_context
from educentral.api.schemas.roles import PermissionView, RoleInput, RoleView
from educentral.core.tenancy import TenantContext
from educentral.services.audit_service import AuditService
from educentral.services.role_service import RoleService

router = APIRouter(tags=["roles"])


def get_role_service(
    tenant: Annotated[TenantContext, Depends(get_tenant_context)],
    db: Annotated[Session, Depends(get_db)],
) -> RoleService:
    """Construye el servicio de roles sobre el contexto multiinstitución verificado."""

    return RoleService(db, tenant.actor)


Roles = Annotated[RoleService, Depends(get_role_service)]
Tenant = Annotated[TenantContext, Depends(get_tenant_context)]
Audit = Annotated[AuditService, Depends(get_audit_service)]


@router.get("/roles")
def list_roles(service: Roles) -> list[RoleView]:
    return service.list_roles()


@router.get("/permissions")
def list_permissions(service: Roles) -> list[PermissionView]:
    return service.catalog()


@router.post("/roles", status_code=201)
def create_role(data: RoleInput, service: Roles, tenant: Tenant, audit: Audit) -> RoleView:
    role = service.save(data)
    audit.record(
        action="role.create",
        entity_type="role",
        entity_id=role.id,
        result="success",
        institution_id=tenant.institution_id,
        actor_user_id=tenant.actor.user_id,
        metadata={"grant_count": len(role.grants)},
    )
    return role


@router.put("/roles/{role_id}")
def update_role(
    role_id: UUID,
    data: RoleInput,
    service: Roles,
    tenant: Tenant,
    audit: Audit,
) -> RoleView:
    role = service.save(data, role_id)
    audit.record(
        action="role.update",
        entity_type="role",
        entity_id=role.id,
        result="success",
        institution_id=tenant.institution_id,
        actor_user_id=tenant.actor.user_id,
        metadata={"grant_count": len(role.grants)},
    )
    return role


@router.post("/roles/{role_id}/deactivate")
def deactivate_role(role_id: UUID, service: Roles, tenant: Tenant, audit: Audit) -> RoleView:
    role = service.deactivate(role_id)
    audit.record(
        action="role.deactivate",
        entity_type="role",
        entity_id=role.id,
        result="success",
        institution_id=tenant.institution_id,
        actor_user_id=tenant.actor.user_id,
    )
    return role
