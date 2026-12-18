"""EDU-65. Run explicitly against an empty, disposable PostgreSQL database."""

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from educentral.database import SessionLocal, set_tenant_context
from educentral.db import seed
from educentral.main import create_app


@pytest.mark.skipif(os.getenv("APP_ENV") != "test", reason="Requires test environment")
def test_personal_audit_scope_and_revocation(monkeypatch: pytest.MonkeyPatch) -> None:
    north = seed.INSTITUTION_NORTE_ID
    password = uuid4().hex
    email = f"qa-{uuid4().hex}@demo.educentral.edu.co"
    account = seed.SeedAccount(email, "QA Demo", "active", ((north, "active", "teacher"),))
    with SessionLocal() as db:
        url = db.get_bind().url
        if url.host != "127.0.0.1" or url.database != "edu65_scope":
            pytest.skip("Requires disposable local edu65_scope")
        assert not db.scalar(
            text("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname=current_user")
        )
        assert not db.scalar(text("SELECT count(*) FROM users"))
        monkeypatch.setattr(seed, "DEMO_ACCOUNTS", (*seed.DEMO_ACCOUNTS, account))
        seed.seed_identity_demo(db, demo_password=password)
        set_tenant_context(db, north)
        db.execute(
            text("""
            INSERT INTO role_permissions (institution_id, role_id, permission_code, scope)
            SELECT institution_id, id, 'audit.read', 'own' FROM roles
            WHERE institution_id=:id AND system_code='teacher'
        """),
            {"id": north},
        )
        db.commit()

    app = create_app()
    with TestClient(app) as admin, TestClient(app) as teacher:
        for client, user in [(admin, "admin.norte@demo.educentral.edu.co"), (teacher, email)]:
            csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
            login = client.post(
                "/api/v1/auth/login",
                json={"email": user, "password": password},
                headers={"X-CSRF-Token": csrf},
            )
            assert login.status_code == 200
        path = "/api/v1/audit-events?action=auth.login"
        assert admin.get(path).json()["total"] == 2
        own = teacher.get(path).json()
        assert own["total"] == len(own["items"]) == 1
        event = own["items"][0]
        assert event["actor_user_id"] == login.json()["user_id"]
        assert event["request_id"] == login.headers["X-Request-Id"]
        assert "metadata" not in event and email not in str(event)
        with SessionLocal() as db:
            set_tenant_context(db, north)
            db.execute(
                text("""
                DELETE FROM role_permissions WHERE institution_id=:id
                AND permission_code='audit.read' AND scope='own'
            """),
                {"id": north},
            )
            db.commit()
        assert teacher.get(path).status_code == 403
        assert admin.get(path).json()["total"] == 2
