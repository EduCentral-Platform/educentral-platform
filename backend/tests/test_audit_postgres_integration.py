"""Pruebas de integración de EDU-21 contra PostgreSQL real (append-only, RLS y aislamiento)."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DatabaseError, SQLAlchemyError

from educentral.config import Settings
from educentral.database import SessionLocal, check_database, set_tenant_context
from educentral.db.seed import INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID, seed_identity_demo
from educentral.main import create_app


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


def _login(client: TestClient, *, email: str, password: str) -> dict:
    csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
        headers={"X-CSRF-Token": csrf},
    )
    assert resp.status_code == 200
    return resp.json()


def test_audit_log_is_append_only_and_isolated_in_postgres() -> None:
    demo_password = "EduCentral.Demo2026!"
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)

    app = create_app(
        Settings(
            app_env="test",
            session_secret="pg-audit-integration-secret",
            cookie_secure=False,
        )
    )
    client = TestClient(app)

    # 1. Login fallido genera evento pre-auth (institution_id IS NULL, sin PII).
    csrf_bad = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    req_bad = f"req_bad_{uuid4().hex[:8]}"
    bad_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin.norte@demo.educentral.edu.co", "password": "wrong-password"},
        headers={"X-CSRF-Token": csrf_bad, "X-Request-Id": req_bad},
    )
    assert bad_resp.status_code == 401

    # 2. Login válido como admin en Norte y creación de rol generan eventos en Norte.
    me = _login(client, email="admin.norte@demo.educentral.edu.co", password=demo_password)
    assert "audit.read" in me["permission_codes"]

    req_role = f"req_role_{uuid4().hex[:8]}"
    role_resp = client.post(
        "/api/v1/roles",
        json={
            "name": f"Auditor-{uuid4().hex[:6]}",
            "grants": [{"permission_code": "institution.read", "scope": "institution"}],
        },
        headers={"X-CSRF-Token": me["csrf_token"], "X-Request-Id": req_role},
    )
    assert role_resp.status_code == 201
    role_id = role_resp.json()["id"]

    # 3. GET /api/v1/audit-events devuelve el evento de creación y NO expone el pre-auth.
    events_resp = client.get("/api/v1/audit-events", params={"action": "role.create"})
    assert events_resp.status_code == 200
    items = events_resp.json()["items"]
    assert any(item["entity_id"] == role_id and item["request_id"] == req_role for item in items)
    assert all(item["request_id"] != req_bad for item in items)

    # 4. Evento insertado en Sur no es visible desde Norte.
    with SessionLocal() as db:
        set_tenant_context(db, INSTITUTION_SUR_ID)
        req_sur = f"req_sur_{uuid4().hex[:8]}"
        db.execute(
            text(
                """
                INSERT INTO audit_log (institution_id, action, entity_type, result, request_id)
                VALUES (:inst, 'role.create', 'role', 'success', :req)
                """
            ),
            {"inst": INSTITUTION_SUR_ID, "req": req_sur},
        )
        db.commit()

    norte_all = client.get("/api/v1/audit-events", params={"limit": 100}).json()["items"]
    assert all(item["request_id"] != req_sur for item in norte_all)

    # 5. Trigger append-only bloquea UPDATE y DELETE con SQLSTATE 55000.
    with SessionLocal() as db:
        set_tenant_context(db, INSTITUTION_NORTE_ID)
        with pytest.raises(DatabaseError) as upd_err:
            db.execute(
                text("UPDATE audit_log SET action = 'tampered' WHERE request_id = :req"),
                {"req": req_role},
            )
            db.flush()
        assert getattr(upd_err.value.orig, "sqlstate", None) == "55000"
        db.rollback()

        set_tenant_context(db, INSTITUTION_NORTE_ID)
        with pytest.raises(DatabaseError) as del_err:
            db.execute(
                text("DELETE FROM audit_log WHERE request_id = :req"),
                {"req": req_role},
            )
            db.flush()
        assert getattr(del_err.value.orig, "sqlstate", None) == "55000"
        db.rollback()
