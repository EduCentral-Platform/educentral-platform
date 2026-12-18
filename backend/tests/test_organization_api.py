"""Pruebas de contrato e integración PostgreSQL para EDU-15 (institución, sedes y jornadas)."""

import io
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from educentral.api.schemas.organization import (
    CampusCreateRequest,
    InstitutionPatchRequest,
    ShiftCreateRequest,
)
from educentral.config import Settings
from educentral.database import SessionLocal, check_database
from educentral.db.seed import INSTITUTION_SUR_ID, seed_identity_demo
from educentral.main import create_app


def _postgres_available() -> bool:
    try:
        check_database()
        return True
    except SQLAlchemyError:
        return False


def _png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), color=(15, 76, 129)).save(buf, format="PNG")
    return buf.getvalue()


def _login(client: TestClient, *, email: str, password: str) -> dict:
    csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
        headers={"X-CSRF-Token": csrf},
    )
    assert resp.status_code == 200
    return resp.json()


def test_openapi_exposes_organization_paths() -> None:
    paths = create_app().openapi()["paths"]
    for path in (
        "/api/v1/institution",
        "/api/v1/institution/logo",
        "/api/v1/campuses",
        "/api/v1/campuses/{id}",
        "/api/v1/shifts",
        "/api/v1/shifts/{id}",
    ):
        assert path in paths


def test_unauthenticated_organization_endpoints_return_401() -> None:
    client = TestClient(create_app())
    assert client.get("/api/v1/institution").status_code == 401
    assert client.get("/api/v1/campuses").status_code == 401
    assert client.get("/api/v1/shifts").status_code == 401


def test_organization_schema_validations() -> None:
    with pytest.raises(ValidationError):
        InstitutionPatchRequest(expected_version=1)
    with pytest.raises(ValidationError):
        InstitutionPatchRequest(expected_version=1, timezone="Invalid/Zone")
    with pytest.raises(ValidationError):
        InstitutionPatchRequest(expected_version=1, primary_color="red")
    with pytest.raises(ValidationError):
        CampusCreateRequest(name="   ")
    with pytest.raises(ValidationError):
        ShiftCreateRequest(campus_id=uuid4(), name="Mañana", start_time="12:00", end_time="08:00")


@pytest.mark.skipif(
    not _postgres_available(),
    reason="PostgreSQL no disponible en este entorno (se ejecuta en Compose / local).",
)
def test_organization_crud_logo_and_isolation_in_postgres(tmp_path: Path) -> None:
    demo_password = "EduCentral.Demo2026!"
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)

    app = create_app(
        Settings(
            app_env="test",
            session_secret="pg-org-integration-secret",
            cookie_secure=False,
            logo_storage_dir=str(tmp_path / "logos"),
        )
    )
    admin = TestClient(app)
    me_admin = _login(admin, email="admin.norte@demo.educentral.edu.co", password=demo_password)
    csrf = me_admin["csrf_token"]

    # 1. GET y PATCH /institution con optimistic locking.
    inst = admin.get("/api/v1/institution").json()
    current_version = inst["version"]

    # Sin CSRF -> 403 CSRF_INVALID.
    assert (
        admin.patch(
            "/api/v1/institution",
            json={"primary_color": "#112233", "expected_version": current_version},
        ).status_code
        == 403
    )

    updated = admin.patch(
        "/api/v1/institution",
        json={"primary_color": "#112233", "expected_version": current_version},
        headers={"X-CSRF-Token": csrf},
    )
    assert updated.status_code == 200
    assert updated.json()["version"] == current_version + 1
    assert updated.json()["primary_color"] == "#112233"

    stale = admin.patch(
        "/api/v1/institution",
        json={"primary_color": "#445566", "expected_version": current_version},
        headers={"X-CSRF-Token": csrf},
    )
    assert stale.status_code == 409
    assert stale.json()["code"] == "VERSION_CONFLICT"

    # 2. Subida y descarga autenticada de logo PNG; SVG rechazado.
    bad_logo = admin.post(
        "/api/v1/institution/logo",
        files={"file": ("logo.svg", b"<svg></svg>", "image/svg+xml")},
        data={"expected_version": str(current_version + 1)},
        headers={"X-CSRF-Token": csrf},
    )
    assert bad_logo.status_code == 422

    ok_logo = admin.post(
        "/api/v1/institution/logo",
        files={"file": ("logo.png", _png_bytes(), "image/png")},
        data={"expected_version": str(current_version + 1)},
        headers={"X-CSRF-Token": csrf},
    )
    assert ok_logo.status_code == 200
    assert ok_logo.json()["has_logo"] is True

    downloaded = admin.get("/api/v1/institution/logo")
    assert downloaded.status_code == 200
    assert downloaded.headers["content-type"] == "image/png"
    assert downloaded.headers["cache-control"] == "private, no-store"

    # 3. CRUD de sedes y jornadas.
    suffix = uuid4().hex[:6]
    campus_resp = admin.post(
        "/api/v1/campuses",
        json={"name": f"  Sede {suffix}  ", "address": "Calle 50 # 10-20"},
        headers={"X-CSRF-Token": csrf},
    )
    assert campus_resp.status_code == 201
    campus_id = campus_resp.json()["id"]
    assert campus_resp.json()["name"] == f"Sede {suffix}"

    dup_campus = admin.post(
        "/api/v1/campuses",
        json={"name": f"SEDE {suffix.upper()}"},
        headers={"X-CSRF-Token": csrf},
    )
    assert dup_campus.status_code == 409
    assert dup_campus.json()["code"] == "DUPLICATE"

    shift_resp = admin.post(
        "/api/v1/shifts",
        json={
            "campus_id": campus_id,
            "name": "Nocturna",
            "start_time": "18:30:00",
            "end_time": "21:30:00",
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert shift_resp.status_code == 201
    assert shift_resp.json()["start_time"] == "18:30:00"

    # Desactivar sede impide crear nuevas jornadas.
    assert (
        admin.delete(f"/api/v1/campuses/{campus_id}", headers={"X-CSRF-Token": csrf}).status_code
        == 204
    )
    inactive_shift = admin.post(
        "/api/v1/shifts",
        json={
            "campus_id": campus_id,
            "name": "Sabatina",
            "start_time": "08:00",
            "end_time": "12:00",
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert inactive_shift.status_code == 409
    assert inactive_shift.json()["code"] == "REFERENCE_CONFLICT"

    # 4. Docente solo lectura (403 en escritura) y aislamiento A/B (404 desde Sur).
    teacher = TestClient(app)
    me_teacher = _login(
        teacher, email="docente.multi@demo.educentral.edu.co", password=demo_password
    )
    assert teacher.get("/api/v1/institution").status_code == 200
    assert (
        teacher.post(
            "/api/v1/campuses",
            json={"name": "NoPermitida"},
            headers={"X-CSRF-Token": me_teacher["csrf_token"]},
        ).status_code
        == 403
    )

    sw = teacher.post(
        "/api/v1/auth/switch-institution",
        json={"institution_id": str(INSTITUTION_SUR_ID)},
        headers={"X-CSRF-Token": me_teacher["csrf_token"]},
    )
    assert sw.status_code == 200
    assert teacher.get(f"/api/v1/campuses/{campus_id}").status_code == 404
