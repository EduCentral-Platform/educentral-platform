"""Pruebas de integración contra PostgreSQL real (Alembic, seed, CP01 y CP24)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from educentral.config import Settings
from educentral.core.security import hash_token
from educentral.database import SessionLocal, check_database
from educentral.db.seed import INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID, seed_identity_demo
from educentral.main import create_app
from educentral.models import AuthSession, User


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
