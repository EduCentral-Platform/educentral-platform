"""Pruebas de contrato HTTP y aislamiento para GET /api/v1/audit-events (EDU-21)."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from educentral.api.deps import get_audit_service, get_tenant_context
from educentral.core.tenancy import TenantContext
from educentral.domain.audit import AuditEventInput, AuditEventRecord, AuditFilters
from educentral.domain.auth import EffectiveGrant, InstitutionSummary, SessionProfile
from educentral.main import create_app
from educentral.services.audit_service import AuditService


class _InMemoryAuditRepository:
    def __init__(self, records: list[AuditEventRecord] | None = None) -> None:
        self.records = list(records or [])

    def append(self, entry: AuditEventInput, *, commit: bool = False) -> AuditEventRecord:
        record = AuditEventRecord(
            id=uuid4(),
            institution_id=entry.institution_id,
            actor_user_id=entry.actor_user_id,
            action=entry.action,
            entity_type=entry.entity_type,
            entity_id=entry.entity_id,
            result=entry.result,
            request_id=entry.request_id,
            metadata=entry.metadata,
            created_at=datetime.now(UTC),
        )
        self.records.append(record)
        return record

    def list_events(
        self,
        *,
        institution_id: UUID,
        filters: AuditFilters,
    ) -> tuple[tuple[AuditEventRecord, ...], int]:
        filtered = [r for r in self.records if r.institution_id == institution_id]
        if filters.action is not None:
            filtered = [r for r in filtered if r.action == filters.action]
        if filters.entity_id is not None:
            filtered = [r for r in filtered if r.entity_id == filters.entity_id]
        if filters.from_at is not None:
            filtered = [r for r in filtered if r.created_at >= filters.from_at]
        if filters.to_at is not None:
            filtered = [r for r in filtered if r.created_at <= filters.to_at]
        if filters.actor_user_id is not None:
            filtered = [r for r in filtered if r.actor_user_id == filters.actor_user_id]
        filtered.sort(key=lambda r: (r.created_at, str(r.id)), reverse=True)
        total = len(filtered)
        page = tuple(filtered[filters.offset : filters.offset + filters.limit])
        return page, total


def _make_tenant(
    *,
    institution_id: UUID,
    grants: tuple[EffectiveGrant, ...],
    user_id: UUID | None = None,
) -> TenantContext:
    actor = SessionProfile(
        user_id=user_id or uuid4(),
        full_name="Usuario Demo",
        email="usuario@demo.educentral.edu.co",
        active_institution_id=institution_id,
        institutions=(InstitutionSummary(id=institution_id, name="Demo"),),
        permission_codes=tuple(sorted({g.permission_code for g in grants})),
        csrf_token="a" * 43,
        effective_grants=grants,
    )
    return TenantContext.from_actor(actor)


def _client_for(tenant: TenantContext, repo: _InMemoryAuditRepository) -> TestClient:
    app = create_app()
    app.dependency_overrides[get_tenant_context] = lambda: tenant
    app.dependency_overrides[get_audit_service] = lambda: AuditService(db=None, repository=repo)
    return TestClient(app)


def test_openapi_exposes_audit_events_path() -> None:
    schema = create_app().openapi()
    assert "/api/v1/audit-events" in schema["paths"]


def test_audit_events_requires_auth_and_permission() -> None:
    unauth = TestClient(create_app()).get("/api/v1/audit-events")
    assert unauth.status_code == 401
    assert unauth.json()["code"] == "AUTH_REQUIRED"

    tenant_no_perm = _make_tenant(
        institution_id=uuid4(),
        grants=(EffectiveGrant("institution.read", "institution"),),
    )
    forbidden = _client_for(tenant_no_perm, _InMemoryAuditRepository()).get("/api/v1/audit-events")
    assert forbidden.status_code == 403
    assert forbidden.json()["code"] == "FORBIDDEN"


def test_audit_events_filters_and_tenant_isolation_and_own_scope() -> None:
    inst_a = uuid4()
    inst_b = uuid4()
    user_1 = uuid4()
    user_2 = uuid4()
    role_id = uuid4()
    now = datetime(2026, 12, 17, 12, 0, tzinfo=UTC)

    records = [
        AuditEventRecord(
            id=uuid4(),
            institution_id=inst_a,
            actor_user_id=user_1,
            action="role.create",
            entity_type="role",
            entity_id=role_id,
            result="success",
            request_id="req_1",
            metadata={"grant_count": 2},
            created_at=now - timedelta(minutes=1),
        ),
        AuditEventRecord(
            id=uuid4(),
            institution_id=inst_a,
            actor_user_id=user_2,
            action="auth.login",
            entity_type="auth_session",
            entity_id=None,
            result="success",
            request_id="req_2",
            metadata=None,
            created_at=now,
        ),
        AuditEventRecord(
            id=uuid4(),
            institution_id=inst_b,
            actor_user_id=user_1,
            action="role.create",
            entity_type="role",
            entity_id=uuid4(),
            result="success",
            request_id="req_3",
            metadata=None,
            created_at=now,
        ),
        AuditEventRecord(
            id=uuid4(),
            institution_id=None,
            actor_user_id=None,
            action="auth.login",
            entity_type="auth_session",
            entity_id=None,
            result="denied",
            request_id="req_4",
            metadata={"reason": "AUTH_INVALID"},
            created_at=now,
        ),
    ]
    repo = _InMemoryAuditRepository(records)

    # Alcance institution en A: solo ve 2 eventos de A (no ve B ni globales pre-auth).
    admin_a = _make_tenant(
        institution_id=inst_a,
        grants=(EffectiveGrant("audit.read", "institution"),),
        user_id=user_1,
    )
    client_a = _client_for(admin_a, repo)
    resp = client_a.get("/api/v1/audit-events")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert [item["request_id"] for item in body["items"]] == ["req_2", "req_1"]
    assert "metadata" not in body["items"][0]

    # Filtro por action y entity_id.
    filtered = client_a.get(f"/api/v1/audit-events?action=role.create&entity_id={role_id}")
    assert filtered.status_code == 200
    assert filtered.json()["total"] == 1
    assert filtered.json()["items"][0]["request_id"] == "req_1"

    # Rango de fechas invertido -> 422 INVALID_INPUT.
    bad_range = client_a.get(
        "/api/v1/audit-events",
        params={"from": now.isoformat(), "to": (now - timedelta(hours=1)).isoformat()},
    )
    assert bad_range.status_code == 422
    assert bad_range.json()["code"] == "INVALID_INPUT"

    # Alcance own: user_1 solo ve su propio evento en A.
    own_a = _make_tenant(
        institution_id=inst_a,
        grants=(EffectiveGrant("audit.read", "own"),),
        user_id=user_1,
    )
    own_resp = _client_for(own_a, repo).get("/api/v1/audit-events")
    assert own_resp.status_code == 200
    assert own_resp.json()["total"] == 1
    assert own_resp.json()["items"][0]["request_id"] == "req_1"
