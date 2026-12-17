"""Pruebas unitarias de sanitización de auditoría y contexto multiinstitución (EDU-21)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from educentral.core.errors import AppError
from educentral.core.tenancy import TenantContext
from educentral.domain.audit import sanitize_metadata
from educentral.domain.auth import EffectiveGrant, InstitutionSummary, SessionProfile


def test_sanitize_metadata_strips_sensitive_keys_recursively() -> None:
    uid = uuid4()
    ts = datetime(2026, 12, 17, 12, 0, tzinfo=UTC)
    cleaned = sanitize_metadata(
        {
            "reason": "AUTH_INVALID",
            "password": "secret-password",
            "nested": {
                "csrf_token": "abc",
                "X-Authorization-Header": "Bearer xyz",
                "entity_ref": uid,
                "at": ts,
            },
            "items": [{"session_cookie": "bad", "count": 2}],
        }
    )

    assert cleaned == {
        "reason": "AUTH_INVALID",
        "nested": {"entity_ref": str(uid), "at": ts.isoformat()},
        "items": [{"count": 2}],
    }
    assert sanitize_metadata({"password": "only-secret"}) is None
    assert sanitize_metadata(None) is None


def test_tenant_context_requires_active_institution() -> None:
    actor = SessionProfile(
        user_id=uuid4(),
        full_name="Usuario Sin Institución",
        email="sin@demo.educentral.edu.co",
        active_institution_id=None,
        institutions=(),
        permission_codes=(),
        csrf_token="a" * 43,
        effective_grants=(),
    )

    with pytest.raises(AppError) as exc:
        TenantContext.from_actor(actor)
    assert exc.value.status_code == 403
    assert exc.value.code == "INSTITUTION_REQUIRED"


def test_tenant_context_checks_permissions_and_same_tenant() -> None:
    inst_a = uuid4()
    inst_b = uuid4()
    actor = SessionProfile(
        user_id=uuid4(),
        full_name="Admin Demo",
        email="admin@demo.educentral.edu.co",
        active_institution_id=inst_a,
        institutions=(InstitutionSummary(id=inst_a, name="Norte"),),
        permission_codes=("audit.read",),
        csrf_token="a" * 43,
        effective_grants=(EffectiveGrant("audit.read", "own"),),
    )
    tenant = TenantContext.from_actor(actor)

    assert tenant.has_permission("audit.read", allowed_scopes=("own", "institution")) is True
    assert tenant.has_permission("audit.read", allowed_scopes=("institution",)) is False
    assert tenant.require_permission("audit.read", allowed_scopes=("own",)) == {"own"}

    with pytest.raises(AppError) as forbidden:
        tenant.require_permission("roles.manage")
    assert forbidden.value.status_code == 403
    assert forbidden.value.code == "FORBIDDEN"

    tenant.ensure_same_tenant(inst_a)
    with pytest.raises(AppError) as cross:
        tenant.ensure_same_tenant(inst_b)
    assert cross.value.status_code == 404
    assert cross.value.code == "NOT_FOUND"
