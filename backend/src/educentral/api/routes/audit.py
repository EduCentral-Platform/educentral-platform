"""Router HTTP de consulta de auditoría (/api/v1/audit-events)."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from educentral.api.deps import get_audit_service, get_tenant_context
from educentral.api.schemas.audit import AuditEventListResponse
from educentral.api.schemas.auth import ErrorResponse
from educentral.core.tenancy import TenantContext
from educentral.domain.audit import AuditFilters
from educentral.services.audit_service import AuditService

router = APIRouter(prefix="/audit-events", tags=["audit-events"])


@router.get(
    "",
    response_model=AuditEventListResponse,
    summary="Consultar eventos auditados",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
def list_audit_events(
    tenant: Annotated[TenantContext, Depends(get_tenant_context)],
    audit: Annotated[AuditService, Depends(get_audit_service)],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
    action: Annotated[str | None, Query(min_length=1, max_length=120)] = None,
    entity_id: Annotated[UUID | None, Query()] = None,
    from_at: Annotated[datetime | None, Query(alias="from")] = None,
    to_at: Annotated[datetime | None, Query(alias="to")] = None,
) -> AuditEventListResponse:
    """Devuelve eventos auditados de la institución activa según el permiso ``audit.read``."""

    filters = AuditFilters(
        limit=limit,
        offset=offset,
        action=action,
        entity_id=entity_id,
        from_at=from_at,
        to_at=to_at,
    )
    page = audit.list_events(tenant=tenant, filters=filters)
    return AuditEventListResponse.from_domain(page)
