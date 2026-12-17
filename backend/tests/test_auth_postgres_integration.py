"""Pruebas de integración contra PostgreSQL real (Alembic, seed, CP01 y CP24)."""

from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from educentral.config import Settings
from educentral.core.security import hash_token
from educentral.database import SessionLocal, check_database, set_tenant_context
from educentral.db.seed import INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID, seed_identity_demo
from educentral.main import create_app
from educentral.models import (
    AuthSession,
    Membership,
    MembershipRole,
    Role,
    RolePermission,
    User,
)
from educentral.repositories.auth_repository import AuthRepository


def _postgres_available() -> bool:
    try:
        check_database()
        return True
    except SQLAlchemyError:
        return False


pytestmark = pytest.mark.skipif(
    not _postgres_available(),
    reason="PostgreSQL no disponible en este entorno (se ejecuta en Compose / local).",
)


def test_seed_is_idempotent_and_auth_flow_persists_in_postgres() -> None:
    demo_password = "EduCentral.Demo2026!"
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)
        seed_identity_demo(db, demo_password=demo_password)
        users_count = len(db.scalars(select(User)).all())
        assert users_count >= 4

    pg_settings = Settings(
        app_env="test",
        session_secret="pg-integration-test-secret",
        cookie_secure=False,
        login_rate_limit_max_attempts=5,
        login_rate_limit_window_seconds=300,
    )
    client = TestClient(create_app(pg_settings))

    # 1. Obtener CSRF pre-auth
    csrf_resp = client.get("/api/v1/auth/csrf")
    assert csrf_resp.status_code == 200
    csrf_token = csrf_resp.json()["csrf_token"]

    # 2. Login válido con usuario multi-institución (case-insensitive CITEXT)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "DOCENTE.MULTI@demo.educentral.edu.co", "password": demo_password},
        headers={"X-CSRF-Token": csrf_token},
    )
    assert login_resp.status_code == 200
    me_data = login_resp.json()
    assert me_data["active_institution_id"] == str(INSTITUTION_NORTE_ID)
    assert len(me_data["institutions"]) == 2
    session_token = client.cookies.get(pg_settings.session_cookie_name)
    assert session_token is not None

    # 3. Verificar persistencia de hash de 32 bytes en PostgreSQL (nunca texto plano)
    with SessionLocal() as db:
        session_row = db.get(AuthSession, hash_token(session_token))
        assert session_row is not None
        assert len(session_row.token_hash) == 32
        assert len(session_row.csrf_hash) == 32
        assert session_row.revoked_at is None

    # 4. Cambiar de institución rota la sesión en PostgreSQL
    switch_resp = client.post(
        "/api/v1/auth/switch-institution",
        json={"institution_id": str(INSTITUTION_SUR_ID)},
        headers={"X-CSRF-Token": me_data["csrf_token"]},
    )
    assert switch_resp.status_code == 200
    assert switch_resp.json()["active_institution_id"] == str(INSTITUTION_SUR_ID)
    rotated_token = client.cookies.get(pg_settings.session_cookie_name)
    assert rotated_token is not None and rotated_token != session_token

    with SessionLocal() as db:
        old_row = db.get(AuthSession, hash_token(session_token))
        new_row = db.get(AuthSession, hash_token(rotated_token))
        assert old_row is not None and old_row.revoked_at is not None
        assert new_row is not None and new_row.revoked_at is None

    # 5. Logout revoca la sesión activa en PostgreSQL
    logout_resp = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": switch_resp.json()["csrf_token"]},
    )
    assert logout_resp.status_code == 204

    with SessionLocal() as db:
        revoked_row = db.get(AuthSession, hash_token(rotated_token))
        assert revoked_row is not None and revoked_row.revoked_at is not None

    # 6. Cookie revocada ya no puede consultar /auth/me
    assert client.get("/api/v1/auth/me").status_code == 401


def test_admin_manages_custom_roles_in_active_institution() -> None:
    demo_password = "EduCentral.Demo2026!"
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)

    client = TestClient(
        create_app(
            Settings(
                app_env="test",
                session_secret="pg-integration-test-secret",
                cookie_secure=False,
            )
        )
    )
    assert client.get("/api/v1/roles").status_code == 401
    assert client.get("/api/v1/permissions").status_code == 401
    csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin.norte@demo.educentral.edu.co", "password": demo_password},
        headers={"X-CSRF-Token": csrf},
    )
    assert login.status_code == 200
    headers = {"X-CSRF-Token": login.json()["csrf_token"]}
    catalog_response = client.get("/api/v1/permissions")
    assert catalog_response.status_code == 200
    catalog = {item["code"]: item for item in catalog_response.json()}
    assert catalog["attendance.read"]["delegable"] is True
    assert catalog["roles.manage"]["delegable"] is False

    base_role = next(role for role in client.get("/api/v1/roles").json() if role["is_system"])
    original = f"Rol de prueba {uuid4()}"
    data = {"name": original, "grants": [{"permission_code": "attendance.read", "scope": "group"}]}
    assert client.post("/api/v1/roles", json=data).status_code == 403
    unknown = client.post(
        "/api/v1/roles",
        json={
            "name": f"Inválido {uuid4()}",
            "grants": [{"permission_code": "no.existe", "scope": "group"}],
        },
        headers=headers,
    )
    assert unknown.status_code == 422
    assert unknown.json()["code"] == "UNKNOWN_PERMISSION"
    created = client.post("/api/v1/roles", json=data, headers=headers)
    assert created.status_code == 201, created.text
    assert created.json()["is_system"] is False
    assert created.json()["status"] == "active"
    assert client.post("/api/v1/roles", json=data, headers=headers).status_code == 409
    path = f"/api/v1/roles/{created.json()['id']}"
    assert (
        client.put(
            path,
            json={**data, "grants": [{"permission_code": "roles.manage", "scope": "institution"}]},
            headers=headers,
        ).status_code
        == 403
    )
    base_path = f"/api/v1/roles/{base_role['id']}"
    assert client.put(base_path, json=data, headers=headers).status_code == 403
    assert client.post(f"{base_path}/deactivate", headers=headers).status_code == 403
    base_after = next(
        role for role in client.get("/api/v1/roles").json() if role["id"] == base_role["id"]
    )
    assert base_after == base_role
    assert (
        client.put(path, json={**data, "name": f"{original} editado"}, headers=headers).status_code
        == 200
    )
    role_id = UUID(created.json()["id"])
    grant = ("attendance.read", "group")
    teacher_grant = ("attendance.read", "assignment")
    with SessionLocal() as db:
        member = db.scalar(
            select(Membership)
            .join(User, User.id == Membership.user_id)
            .where(Membership.institution_id == INSTITUTION_NORTE_ID)
            .where(User.email == "docente.multi@demo.educentral.edu.co")
        )
        assert member is not None
        user_id, membership_id = member.user_id, member.id
        set_tenant_context(db, INSTITUTION_NORTE_ID)
        db.add(
            MembershipRole(
                institution_id=INSTITUTION_NORTE_ID,
                membership_id=membership_id,
                role_id=role_id,
            )
        )
        db.commit()
        set_tenant_context(db, INSTITUTION_SUR_ID)
        foreign_role = Role(institution_id=INSTITUTION_SUR_ID, name=f"Sur {uuid4()}")
        db.add(foreign_role)
        db.flush()
        foreign_id = foreign_role.id
        db.commit()

        effective = AuthRepository(db).list_effective_grants(
            user_id=user_id,
            institution_id=INSTITUTION_NORTE_ID,
        )
        effective_pairs = {(item.permission_code, item.scope) for item in effective}
        assert grant in effective_pairs
        assert teacher_grant in effective_pairs
        assert ("roles.manage", "institution") not in effective_pairs

    assert client.put(f"/api/v1/roles/{foreign_id}", json=data, headers=headers).status_code == 404
    assert client.post(f"/api/v1/roles/{foreign_id}/deactivate", headers=headers).status_code == 404
    inactive = client.post(f"{path}/deactivate", headers=headers)
    assert inactive.status_code == 200
    assert inactive.json()["status"] == "inactive"
    assert inactive.json()["grants"] == [{"permission_code": "attendance.read", "scope": "group"}]
    assert client.post(f"{path}/deactivate", headers=headers).status_code == 200
    inactive_edit = client.put(
        path,
        json={**data, "name": f"{original} reactivado"},
        headers=headers,
    )
    assert inactive_edit.status_code == 409
    assert inactive_edit.json()["code"] == "ROLE_INACTIVE"
    listed = client.get("/api/v1/roles").json()
    assert any(role["is_system"] for role in listed)
    listed_created = next(role for role in listed if role["id"] == created.json()["id"])
    assert listed_created["status"] == "inactive"
    assert listed_created["grants"] == [{"permission_code": "attendance.read", "scope": "group"}]
    with SessionLocal() as db:
        effective = AuthRepository(db).list_effective_grants(
            user_id=user_id,
            institution_id=INSTITUTION_NORTE_ID,
        )
        effective_pairs = {(item.permission_code, item.scope) for item in effective}
        assert grant not in effective_pairs
        assert teacher_grant in effective_pairs
        assert db.get(MembershipRole, (INSTITUTION_NORTE_ID, membership_id, role_id)) is not None
        retained_grant = db.scalar(
            select(RolePermission).where(
                RolePermission.institution_id == INSTITUTION_NORTE_ID,
                RolePermission.role_id == role_id,
                RolePermission.permission_code == "attendance.read",
                RolePermission.scope == "group",
            )
        )
        assert retained_grant is not None
