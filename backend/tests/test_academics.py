from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from educentral.api.deps import get_db
from educentral.api.schemas.academics import (
    AcademicYearCreate,
    AcademicYearPatch,
    GradeLevelCreate,
    GradeLevelPatch,
    GroupCreate,
    GroupPatch,
    PeriodCreate,
    PeriodPatch,
    SubjectCreate,
    SubjectPatch,
)
from educentral.config import Settings
from educentral.database import engine, set_tenant_context
from educentral.db.seed import INSTITUTION_NORTE_ID as NORTH
from educentral.db.seed import INSTITUTION_SUR_ID as SOUTH
from educentral.db.seed import seed_identity_demo
from educentral.main import create_app

PASSWORD = "EduCentral.Demo2026!"


@pytest.fixture
def db():
    try:
        conn = engine.connect()
    except OperationalError:
        pytest.skip("Se necesita PostgreSQL para la integración")
    with conn:
        transaction = conn.begin()
        try:
            with Session(conn, join_transaction_mode="create_savepoint") as session:
                seed_identity_demo(session, demo_password=PASSWORD)
            yield conn
        finally:
            transaction.rollback()


def build_app(db):
    def session():
        with Session(
            db, join_transaction_mode="create_savepoint", expire_on_commit=False, autoflush=False
        ) as current:
            yield current

    app = create_app(
        Settings(
            app_env="test",
            cookie_secure=False,
            session_secret="academics-integration-test-secret",
        )
    )
    app.dependency_overrides[get_db] = session
    return app


def login(app, email):
    client = TestClient(app)
    csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": PASSWORD},
        headers={"X-CSRF-Token": csrf},
    )
    assert response.status_code == 200, response.text
    client.headers.update({"X-CSRF-Token": response.json()["csrf_token"]})
    return client


def base_catalogs(client, year=2026):
    year_row = client.post(
        "/api/v1/academic-years",
        json={"year": year, "start_date": f"{year}-01-01", "end_date": f"{year}-12-31"},
    )
    assert year_row.status_code == 201, year_row.text
    grade = client.post("/api/v1/grade-levels", json={"name": f"Grado {year}", "order_index": 1})
    assert grade.status_code == 201, grade.text
    campuses = client.get("/api/v1/campuses").json()["items"]
    campus = next(item for item in campuses if item["status"] == "active")
    shifts = client.get("/api/v1/shifts", params={"campus_id": campus["id"]}).json()["items"]
    shift = next(item for item in shifts if item["status"] == "active")
    return year_row.json(), grade.json(), campus, shift


def create_group(client, year_id, grade_id, shift_id, name="6 A"):
    response = client.post(
        "/api/v1/groups",
        json={
            "name": name,
            "academic_year_id": year_id,
            "grade_level_id": grade_id,
            "shift_id": shift_id,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_academic_schema_validations():
    with pytest.raises(ValidationError):
        AcademicYearCreate(year=1899, start_date="2026-01-01", end_date="2026-12-31")
    with pytest.raises(ValidationError):
        AcademicYearCreate(year=2026, start_date="2026-12-31", end_date="2026-01-01")
    with pytest.raises(ValidationError):
        AcademicYearPatch()
    with pytest.raises(ValidationError):
        AcademicYearPatch(start_date=None)
    with pytest.raises(ValidationError):
        GradeLevelCreate(name="   ", order_index=0)
    with pytest.raises(ValidationError):
        GradeLevelCreate(name="Primero", order_index=-1)
    with pytest.raises(ValidationError):
        GradeLevelPatch()
    with pytest.raises(ValidationError):
        GroupCreate(
            name="",
            shift_id=uuid4(),
            grade_level_id=uuid4(),
            academic_year_id=uuid4(),
        )
    with pytest.raises(ValidationError):
        GroupPatch(name=None)
    with pytest.raises(ValidationError):
        SubjectCreate(name="Matemáticas", code=" ")
    with pytest.raises(ValidationError):
        SubjectPatch()
    period = {
        "name": "Primer periodo",
        "academic_year_id": uuid4(),
        "start_date": "2026-01-01",
        "end_date": "2026-03-31",
        "weight_percent": "40.00",
    }
    assert PeriodCreate.model_validate(period).weight_percent == "40.00"
    for invalid_weight in ("101", "50.123", "-1", "abc", 40):
        with pytest.raises(ValidationError):
            PeriodCreate.model_validate({**period, "weight_percent": invalid_weight})
    with pytest.raises(ValidationError):
        PeriodCreate.model_validate({**period, "end_date": "2025-12-31"})
    with pytest.raises(ValidationError):
        PeriodPatch(expected_version=1)
    with pytest.raises(ValidationError):
        PeriodPatch(expected_version=1, name=None)
    with pytest.raises(ValidationError):
        PeriodPatch(expected_version=1, weight_percent="100.001")
    assert PeriodPatch(expected_version=2, name="Nuevo").expected_version == 2


def test_academic_openapi_contract():
    app = create_app()
    schema = app.openapi()
    paths = schema["paths"]
    for path in (
        "/api/v1/academic-years",
        "/api/v1/academic-years/{id}",
        "/api/v1/grade-levels",
        "/api/v1/grade-levels/{id}",
        "/api/v1/groups",
        "/api/v1/groups/{id}",
        "/api/v1/subjects",
        "/api/v1/subjects/{id}",
        "/api/v1/periods",
        "/api/v1/periods/{id}",
        "/api/v1/periods/{id}/open",
    ):
        assert path in paths
    for method in ("get", "post"):
        assert method in paths["/api/v1/academic-years"]
    for method in ("get", "patch", "delete"):
        assert method in paths["/api/v1/periods/{id}"]
    assert "post" in paths["/api/v1/periods/{id}/open"]
    schemas = schema["components"]["schemas"]
    for name in (
        "AcademicYear",
        "AcademicYearCreate",
        "AcademicYearPatch",
        "AcademicYearList",
        "GradeLevel",
        "GradeLevelCreate",
        "GradeLevelPatch",
        "GradeLevelList",
        "Group",
        "GroupCreate",
        "GroupPatch",
        "GroupList",
        "Subject",
        "SubjectCreate",
        "SubjectPatch",
        "SubjectList",
        "Period",
        "PeriodCreate",
        "PeriodPatch",
        "PeriodList",
        "PeriodOpen",
    ):
        assert name in schemas
    assert "expected_version" in schemas["PeriodPatch"]["required"]
    assert set(schemas["PeriodOpen"]["required"]) == {"expected_version"}
    period_patch = schemas["PeriodPatch"]["properties"]
    assert "status" not in period_patch and "version" not in period_patch
    period_schema = schemas["Period"]["properties"]
    assert period_schema["weight_percent"]["pattern"] == (
        r"^(100(\.0{1,2})?|[0-9]{1,2}(\.[0-9]{1,2})?)$"
    )


def test_academic_authentication_and_permissions(db):
    app = build_app(db)
    anonymous = TestClient(app)
    for path in (
        "/api/v1/academic-years",
        "/api/v1/grade-levels",
        "/api/v1/groups",
        "/api/v1/subjects",
        "/api/v1/periods",
    ):
        assert anonymous.get(path).status_code == 401
    teacher = login(app, "docente.multi@demo.educentral.edu.co")
    assert teacher.get("/api/v1/academic-years").status_code == 403
    assert teacher.get("/api/v1/periods").json()["code"] == "FORBIDDEN"
    response = teacher.post("/api/v1/subjects", json={"name": "Arte", "code": "ART"})
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"

    admin = login(app, "admin.norte@demo.educentral.edu.co")
    bad_csrf = admin.post(
        "/api/v1/subjects",
        json={"name": "Arte", "code": "ART"},
        headers={"X-CSRF-Token": "invalid"},
    )
    assert bad_csrf.status_code == 403
    assert bad_csrf.json()["code"] == "CSRF_INVALID"
    assert admin.get("/api/v1/academic-years", params={"limit": 101}).status_code == 422
    assert admin.get("/api/v1/groups", params={"campus_id": "no-es-uuid"}).status_code == 422


def test_academic_catalogs_lifecycle_and_isolation(db):
    app = build_app(db)
    north = login(app, "admin.norte@demo.educentral.edu.co")
    south = login(app, "docente.multi@demo.educentral.edu.co")
    db.execute(
        text(
            """INSERT INTO membership_roles(institution_id,membership_id,role_id)
            SELECT m.institution_id,m.id,r.id FROM memberships m
            JOIN roles r ON m.institution_id=r.institution_id
            JOIN users u ON u.id=m.user_id
            WHERE m.institution_id=:tenant AND r.system_code='admin'
              AND u.email='docente.multi@demo.educentral.edu.co'
            ON CONFLICT DO NOTHING"""
        ),
        {"tenant": SOUTH},
    )
    switched = south.post("/api/v1/auth/switch-institution", json={"institution_id": str(SOUTH)})
    assert switched.status_code == 200, switched.text
    south.headers.update({"X-CSRF-Token": switched.json()["csrf_token"]})

    # Años académicos: fechas, unicidad, solapamiento y edición.
    year, grade, campus, shift = base_catalogs(north)
    assert year["status"] == "active" and year["year"] == 2026
    duplicate_year = north.post(
        "/api/v1/academic-years",
        json={"year": 2026, "start_date": "2027-01-01", "end_date": "2027-12-31"},
    )
    assert duplicate_year.status_code == 409
    assert duplicate_year.json()["code"] == "DUPLICATE"
    overlap_year = north.post(
        "/api/v1/academic-years",
        json={"year": 2027, "start_date": "2026-06-01", "end_date": "2027-06-01"},
    )
    assert overlap_year.status_code == 409
    assert overlap_year.json()["code"] == "REFERENCE_CONFLICT"
    invalid_year = north.post(
        "/api/v1/academic-years",
        json={"year": 2027, "start_date": "2027-12-31", "end_date": "2027-01-01"},
    )
    assert invalid_year.status_code == 422
    other_year = north.post(
        "/api/v1/academic-years",
        json={"year": 2027, "start_date": "2027-01-01", "end_date": "2027-12-31"},
    )
    assert other_year.status_code == 201
    updated_year = north.patch(
        f"/api/v1/academic-years/{other_year.json()['id']}",
        json={"end_date": "2027-11-30"},
    )
    assert updated_year.status_code == 200
    assert updated_year.json()["end_date"] == "2027-11-30"
    assert (
        north.patch(f"/api/v1/academic-years/{other_year.json()['id']}", json={}).status_code == 422
    )
    invalid_range = north.patch(
        f"/api/v1/academic-years/{other_year.json()['id']}",
        json={"start_date": "2027-12-15"},
    )
    assert invalid_range.status_code == 422
    assert south.get(f"/api/v1/academic-years/{year['id']}").status_code == 404
    assert (
        south.patch(
            f"/api/v1/academic-years/{year['id']}", json={"end_date": "2026-11-30"}
        ).status_code
        == 404
    )
    assert south.get("/api/v1/academic-years").json()["total"] == 0
    south_year = south.post(
        "/api/v1/academic-years",
        json={"year": 2026, "start_date": "2026-01-01", "end_date": "2026-12-31"},
    )
    assert south_year.status_code == 201

    # Grados: orden, duplicado, edición y aislamiento.
    assert north.get("/api/v1/grade-levels").json()["items"][0]["name"] == grade["name"]
    duplicate_grade = north.post(
        "/api/v1/grade-levels", json={"name": grade["name"], "order_index": 2}
    )
    assert duplicate_grade.status_code == 409
    assert duplicate_grade.json()["code"] == "DUPLICATE"
    second_grade = north.post("/api/v1/grade-levels", json={"name": "Sexto", "order_index": 0})
    assert second_grade.status_code == 201
    assert north.get("/api/v1/grade-levels").json()["items"][0]["name"] == "Sexto"
    patched_grade = north.patch(
        f"/api/v1/grade-levels/{second_grade.json()['id']}",
        json={"name": "Sexto A", "order_index": 2},
    )
    assert patched_grade.status_code == 200
    assert patched_grade.json()["name"] == "Sexto A"
    assert south.get(f"/api/v1/grade-levels/{grade['id']}").status_code == 404
    assert (
        south.post("/api/v1/grade-levels", json={"name": "Sexto A", "order_index": 0}).status_code
        == 201
    )

    # Grupos: referencias activas, filtros por sede/jornada, duplicado y protección.
    group = create_group(north, year["id"], grade["id"], shift["id"])
    year_2027 = north.post(
        "/api/v1/academic-years",
        json={"year": 2028, "start_date": "2028-01-01", "end_date": "2028-12-31"},
    ).json()
    same_name_other_year = create_group(
        north, year_2027["id"], grade["id"], shift["id"], name="6 A"
    )
    assert same_name_other_year["academic_year_id"] == year_2027["id"]
    duplicate_group = north.post(
        "/api/v1/groups",
        json={
            "name": "6 A",
            "academic_year_id": year["id"],
            "grade_level_id": grade["id"],
            "shift_id": shift["id"],
        },
    )
    assert duplicate_group.status_code == 409
    assert duplicate_group.json()["code"] == "DUPLICATE"
    assert (
        north.post(
            "/api/v1/groups",
            json={
                "name": "Otro",
                "academic_year_id": str(uuid4()),
                "grade_level_id": grade["id"],
                "shift_id": shift["id"],
            },
        ).status_code
        == 404
    )
    assert north.get("/api/v1/groups", params={"campus_id": campus["id"]}).json()["total"] == 2
    assert (
        north.get(
            "/api/v1/groups", params={"shift_id": shift["id"], "academic_year_id": year["id"]}
        ).json()["total"]
        == 1
    )
    assert (
        north.get(
            "/api/v1/groups",
            params={"campus_id": str(uuid4())},
        ).json()["total"]
        == 0
    )
    assert south.get("/api/v1/groups").json()["total"] == 0
    assert south.get(f"/api/v1/groups/{group['id']}").status_code == 404
    assert (
        north.patch(f"/api/v1/groups/{group['id']}", json={"name": "6 A actualizado"}).json()[
            "name"
        ]
        == "6 A actualizado"
    )
    assert north.patch(f"/api/v1/groups/{group['id']}", json={"name": "6 A"}).status_code == 200

    # Protección de referencias activas: año y grado con grupo activo no se desactivan.
    assert north.delete(f"/api/v1/academic-years/{year['id']}").status_code == 409
    assert north.delete(f"/api/v1/grade-levels/{grade['id']}").status_code == 409

    # Grupo con matrícula activa no se desactiva; al retirarla sí conserva historial.
    student = north.post(
        "/api/v1/students",
        json={
            "external_id": f"EDU18-{uuid4().hex[:8]}",
            "first_name": "Ana",
            "last_name": "Prueba",
            "status": "active",
        },
    )
    assert student.status_code == 201, student.text
    enrollment = north.post(
        "/api/v1/enrollments",
        json={
            "student_id": student.json()["id"],
            "group_id": group["id"],
            "start_date": "2026-02-01",
        },
    )
    assert enrollment.status_code == 201, enrollment.text
    blocked_group_delete = north.delete(f"/api/v1/groups/{group['id']}")
    assert blocked_group_delete.status_code == 409
    assert blocked_group_delete.json()["code"] == "REFERENCE_CONFLICT"
    assert (
        north.patch(
            f"/api/v1/enrollments/{enrollment.json()['id']}", json={"status": "withdrawn"}
        ).status_code
        == 200
    )
    assert north.delete(f"/api/v1/groups/{group['id']}").status_code == 204
    assert north.get(f"/api/v1/groups/{group['id']}").json()["status"] == "inactive"
    assert north.delete(f"/api/v1/groups/{group['id']}").status_code == 204
    assert (
        north.patch(f"/api/v1/groups/{group['id']}", json={"name": "No permitido"}).status_code
        == 409
    )
    # El historial de la matrícula conserva el grupo referenciado.
    detail = north.get(f"/api/v1/students/{student.json()['id']}/roster").json()
    assert any(row["group_id"] == group["id"] for row in detail["enrollments"])

    # Un grupo inactivo deja de impedir la baja del grado y del año.
    inactive_group = create_group(north, year_2027["id"], grade["id"], shift["id"], "7 A")
    assert north.delete(f"/api/v1/groups/{inactive_group['id']}").status_code == 204
    year_with_only_inactive_group = north.post(
        "/api/v1/academic-years",
        json={"year": 2029, "start_date": "2029-01-01", "end_date": "2029-12-31"},
    ).json()
    temp_group = create_group(
        north, year_with_only_inactive_group["id"], grade["id"], shift["id"], "8 A"
    )
    assert north.delete(f"/api/v1/groups/{temp_group['id']}").status_code == 204
    assert (
        north.delete(f"/api/v1/academic-years/{year_with_only_inactive_group['id']}").status_code
        == 204
    )
    assert (
        north.get(f"/api/v1/academic-years/{year_with_only_inactive_group['id']}").json()["status"]
        == "inactive"
    )

    # Crear grupo con referencias inactivas devuelve REFERENCE_CONFLICT.
    inactive_group_ref = north.post(
        "/api/v1/groups",
        json={
            "name": "8 B",
            "academic_year_id": year_with_only_inactive_group["id"],
            "grade_level_id": grade["id"],
            "shift_id": shift["id"],
        },
    )
    assert inactive_group_ref.status_code == 409
    assert inactive_group_ref.json()["code"] == "REFERENCE_CONFLICT"
    inactive_grade = north.post(
        "/api/v1/grade-levels", json={"name": "Inactivo", "order_index": 99}
    ).json()
    assert north.delete(f"/api/v1/grade-levels/{inactive_grade['id']}").status_code == 204
    assert (
        north.post(
            "/api/v1/groups",
            json={
                "name": "8 C",
                "academic_year_id": year["id"],
                "grade_level_id": inactive_grade["id"],
                "shift_id": shift["id"],
            },
        ).json()["code"]
        == "REFERENCE_CONFLICT"
    )

    # Materias: código único por institución, edición y desactivación lógica.
    subject = north.post(
        "/api/v1/subjects", json={"name": "Matemáticas", "code": f"MAT-{uuid4().hex[:4]}"}
    )
    assert subject.status_code == 201
    duplicate_subject = north.post(
        "/api/v1/subjects", json={"name": "Otra", "code": subject.json()["code"]}
    )
    assert duplicate_subject.status_code == 409
    assert duplicate_subject.json()["code"] == "DUPLICATE"
    updated_subject = north.patch(
        f"/api/v1/subjects/{subject.json()['id']}",
        json={"name": "Matemáticas aplicadas"},
    )
    assert updated_subject.status_code == 200
    assert south.get(f"/api/v1/subjects/{subject.json()['id']}").status_code == 404
    assert (
        south.post(
            "/api/v1/subjects", json={"name": "Otra", "code": subject.json()["code"]}
        ).status_code
        == 201
    )
    assert north.delete(f"/api/v1/subjects/{subject.json()['id']}").status_code == 204
    assert north.get(f"/api/v1/subjects/{subject.json()['id']}").json()["status"] == "inactive"
    assert north.delete(f"/api/v1/subjects/{subject.json()['id']}").status_code == 204
    assert north.get("/api/v1/subjects").json()["total"] == 1

    # Año académico no puede reducir su rango por debajo de un periodo existente.
    period = north.post(
        "/api/v1/periods",
        json={
            "name": "P1",
            "academic_year_id": year["id"],
            "start_date": "2026-01-15",
            "end_date": "2026-06-30",
            "weight_percent": "100",
        },
    )
    assert period.status_code == 201, period.text
    shrink = north.patch(
        f"/api/v1/academic-years/{year['id']}",
        json={"start_date": "2026-02-01"},
    )
    assert shrink.status_code == 409
    assert shrink.json()["code"] == "REFERENCE_CONFLICT"
    assert north.delete(f"/api/v1/academic-years/{year['id']}").status_code == 409
    assert north.delete(f"/api/v1/periods/{period.json()['id']}").status_code == 204
    assert north.delete(f"/api/v1/academic-years/{year['id']}").status_code == 204


def test_academic_periods_weights_version_and_open(db):
    app = build_app(db)
    client = login(app, "admin.norte@demo.educentral.edu.co")
    year, _, _, _ = base_catalogs(client, 2026)
    other_year, _, _, _ = base_catalogs(client, 2027)

    def create_period(year_id, name, start, end, weight):
        return client.post(
            "/api/v1/periods",
            json={
                "name": name,
                "academic_year_id": year_id,
                "start_date": start,
                "end_date": end,
                "weight_percent": weight,
            },
        )

    first = create_period(year["id"], "Primer periodo", "2026-01-01", "2026-04-30", "40")
    assert first.status_code == 201, first.text
    assert first.json()["weight_percent"] == "40.00"
    assert first.json()["status"] == "planned"
    assert first.json()["version"] == 1
    duplicate_name = create_period(year["id"], "Primer periodo", "2026-05-01", "2026-06-30", "10")
    assert duplicate_name.status_code == 409
    assert duplicate_name.json()["code"] == "DUPLICATE"
    overlap = create_period(year["id"], "Solapado", "2026-04-30", "2026-07-31", "10")
    assert overlap.status_code == 409
    assert overlap.json()["code"] == "REFERENCE_CONFLICT"
    outside = create_period(year["id"], "Fuera", "2025-12-31", "2026-03-31", "10")
    assert outside.status_code == 422
    assert outside.json()["code"] == "INVALID_INPUT"
    invalid_dates = create_period(year["id"], "Invertido", "2026-08-31", "2026-08-01", "10")
    assert invalid_dates.status_code == 422
    invalid_weight = create_period(year["id"], "Peso inválido", "2026-05-01", "2026-06-30", "101")
    assert invalid_weight.status_code == 422

    second = create_period(year["id"], "Segundo periodo", "2026-05-01", "2026-08-31", "30.0")
    assert second.status_code == 201
    assert second.json()["weight_percent"] == "30.00"
    second_id = second.json()["id"]

    # Edición con versión y estado planificado.
    assert (
        client.patch(
            f"/api/v1/periods/{first.json()['id']}", json={"name": "Sin versión"}
        ).status_code
        == 422
    )
    stale = client.patch(
        f"/api/v1/periods/{first.json()['id']}",
        json={"name": "Primero", "expected_version": 9},
    )
    assert stale.status_code == 409
    assert stale.json()["code"] == "VERSION_CONFLICT"
    assert stale.json()["details"]["current_version"] == 1
    patched = client.patch(
        f"/api/v1/periods/{first.json()['id']}",
        json={"name": "Primero", "start_date": "2026-01-10", "expected_version": 1},
    )
    assert patched.status_code == 200
    assert patched.json()["version"] == 2
    assert patched.json()["start_date"] == "2026-01-10"
    outside_patch = client.patch(
        f"/api/v1/periods/{second_id}",
        json={"end_date": "2027-01-01", "expected_version": 1},
    )
    assert outside_patch.status_code == 422
    overlap_patch = client.patch(
        f"/api/v1/periods/{second_id}",
        json={"start_date": "2026-04-01", "expected_version": 1},
    )
    assert overlap_patch.status_code == 409
    assert overlap_patch.json()["code"] == "REFERENCE_CONFLICT"

    # Listado y filtros.
    listed = client.get("/api/v1/periods", params={"academic_year_id": year["id"]})
    assert listed.status_code == 200
    assert listed.json()["total"] == 2
    assert [item["name"] for item in listed.json()["items"]] == [
        "Primero",
        "Segundo periodo",
    ]
    assert (
        client.get(
            "/api/v1/periods", params={"academic_year_id": year["id"], "status": "open"}
        ).json()["total"]
        == 0
    )
    assert client.get("/api/v1/periods", params={"status": "other"}).status_code == 422
    unknown_year = client.get("/api/v1/periods", params={"academic_year_id": str(uuid4())})
    assert unknown_year.json()["total"] == 0

    # Apertura: primero rechaza suma distinta de 100 %, luego abre y bloquea cambios.
    sum_error = client.post(
        f"/api/v1/periods/{first.json()['id']}/open", json={"expected_version": 2}
    )
    assert sum_error.status_code == 422
    assert sum_error.json()["code"] == "INVALID_WEIGHT_SUM"
    assert sum_error.json()["details"] == {"expected": "100.00", "observed": "70.00"}
    assert client.get(f"/api/v1/periods/{first.json()['id']}").json()["version"] == 2
    weight_fix = client.patch(
        f"/api/v1/periods/{second_id}",
        json={"weight_percent": "60.00", "expected_version": 1},
    )
    assert weight_fix.status_code == 200
    assert weight_fix.json()["version"] == 2
    stale_open = client.post(
        f"/api/v1/periods/{first.json()['id']}/open", json={"expected_version": 1}
    )
    assert stale_open.status_code == 409
    assert stale_open.json()["code"] == "VERSION_CONFLICT"
    assert stale_open.json()["details"]["current_version"] == 2
    opened = client.post(f"/api/v1/periods/{first.json()['id']}/open", json={"expected_version": 2})
    assert opened.status_code == 200, opened.text
    assert opened.json()["status"] == "open"
    assert opened.json()["version"] == 3
    assert (
        client.get(
            "/api/v1/periods", params={"academic_year_id": year["id"], "status": "open"}
        ).json()["total"]
        == 1
    )
    reopen = client.post(f"/api/v1/periods/{first.json()['id']}/open", json={"expected_version": 3})
    assert reopen.status_code == 409
    assert reopen.json()["code"] == "PERIOD_STATE_CONFLICT"
    edit_open = client.patch(
        f"/api/v1/periods/{first.json()['id']}",
        json={"name": "Otro nombre", "expected_version": 3},
    )
    assert edit_open.status_code == 409
    assert edit_open.json()["code"] == "PERIOD_STATE_CONFLICT"
    delete_open = client.delete(f"/api/v1/periods/{first.json()['id']}")
    assert delete_open.status_code == 409
    assert delete_open.json()["code"] == "PERIOD_STATE_CONFLICT"
    delete_planned = client.delete(f"/api/v1/periods/{second_id}")
    assert delete_planned.status_code == 204
    inactivated = client.get(f"/api/v1/periods/{second_id}").json()
    assert inactivated["status"] == "inactive"
    assert inactivated["version"] == 3
    assert client.delete(f"/api/v1/periods/{second_id}").status_code == 204

    # Un periodo inactivo no cuenta para la suma; el año 2027 puede configurarse aparte.
    other = create_period(other_year["id"], "Único", "2027-01-01", "2027-12-31", "100.00")
    assert other.status_code == 201
    assert (
        client.post(
            f"/api/v1/periods/{other.json()['id']}/open", json={"expected_version": 1}
        ).json()["status"]
        == "open"
    )

    # Un periodo cerrado no se edita ni se desactiva (estado impuesto por BD en esta prueba).
    closed_row = create_period(year["id"], "Tercero", "2026-09-01", "2026-12-31", "0").json()
    set_tenant_context(db, NORTH)
    db.execute(
        text("UPDATE academic_periods SET status='closed' WHERE id=:id"),
        {"id": closed_row["id"]},
    )
    closed_patch = client.patch(
        f"/api/v1/periods/{closed_row['id']}",
        json={"name": "Cerrado", "expected_version": 1},
    )
    assert closed_patch.status_code == 409
    assert closed_patch.json()["code"] == "PERIOD_STATE_CONFLICT"
    closed_delete = client.delete(f"/api/v1/periods/{closed_row['id']}")
    assert closed_delete.status_code == 409
    assert closed_delete.json()["code"] == "PERIOD_STATE_CONFLICT"


def test_academic_cross_tenant_period_open_and_filters(db):
    app = build_app(db)
    north = login(app, "admin.norte@demo.educentral.edu.co")
    south = login(app, "docente.multi@demo.educentral.edu.co")
    db.execute(
        text(
            """INSERT INTO membership_roles(institution_id,membership_id,role_id)
            SELECT m.institution_id,m.id,r.id FROM memberships m
            JOIN roles r ON m.institution_id=r.institution_id
            JOIN users u ON u.id=m.user_id
            WHERE m.institution_id=:tenant AND r.system_code='admin'
              AND u.email='docente.multi@demo.educentral.edu.co'
            ON CONFLICT DO NOTHING"""
        ),
        {"tenant": SOUTH},
    )
    switched = south.post("/api/v1/auth/switch-institution", json={"institution_id": str(SOUTH)})
    south.headers.update({"X-CSRF-Token": switched.json()["csrf_token"]})
    north_year, north_grade, _north_campus, north_shift = base_catalogs(north, 2026)
    # La docente administradora del Sur no ve catálogos del Norte.
    assert south.get("/api/v1/groups").json()["total"] == 0
    assert south.get("/api/v1/periods").json()["total"] == 0
    assert (
        south.post(
            "/api/v1/groups",
            json={
                "name": "6 A",
                "academic_year_id": north_year["id"],
                "grade_level_id": north_grade["id"],
                "shift_id": north_shift["id"],
            },
        ).status_code
        == 404
    )
    assert (
        north.post(
            "/api/v1/periods",
            json={
                "name": "P1",
                "academic_year_id": north_year["id"],
                "start_date": "2026-01-01",
                "end_date": "2026-12-31",
                "weight_percent": "100",
            },
        ).status_code
        == 201
    )
    # En el Sur puede repetir año y código sin colisionar con el Norte.
    assert (
        south.post(
            "/api/v1/academic-years",
            json={"year": 2026, "start_date": "2026-01-01", "end_date": "2026-12-31"},
        ).status_code
        == 201
    )
    assert south.get(f"/api/v1/academic-years/{north_year['id']}").status_code == 404
    assert (
        south.patch(
            f"/api/v1/academic-years/{north_year['id']}",
            json={"end_date": "2026-11-30"},
        ).status_code
        == 404
    )
    assert south.delete(f"/api/v1/academic-years/{north_year['id']}").status_code == 404
    assert (
        south.post("/api/v1/subjects", json={"name": "Matemáticas", "code": "MAT"}).status_code
        == 201
    )
    assert (
        north.post("/api/v1/subjects", json={"name": "Matemáticas", "code": "MAT"}).status_code
        == 201
    )


def test_academic_database_constraints(db):
    tenant = NORTH
    set_tenant_context(db, tenant)
    year_id, other_year = uuid4(), uuid4()
    grade_id, grade2 = uuid4(), uuid4()
    subject_id = uuid4()
    shift = db.execute(
        text("SELECT id FROM shifts WHERE institution_id=:tenant LIMIT 1"), {"tenant": tenant}
    ).scalar_one()
    params = {"tenant": tenant}

    def execute(sql, **values):
        return db.execute(text(sql), {**params, **values})

    def reject(code, sql, **values):
        with pytest.raises(IntegrityError) as err, db.begin_nested():
            execute(sql, **values)
        assert err.value.orig.sqlstate == code

    execute(
        """INSERT INTO academic_years(institution_id,id,year,start_date,end_date)
        VALUES (:tenant,:id,2026,'2026-01-01','2026-12-31')""",
        id=year_id,
    )
    reject(
        "23505",
        """INSERT INTO academic_years(institution_id,year,start_date,end_date)
        VALUES (:tenant,2026,'2027-01-01','2027-12-31')""",
    )
    reject(
        "23P01",
        """INSERT INTO academic_years(institution_id,year,start_date,end_date)
        VALUES (:tenant,2027,'2026-06-01','2027-06-01')""",
    )
    reject(
        "23514",
        """INSERT INTO academic_years(institution_id,year,start_date,end_date)
        VALUES (:tenant,1899,'2028-01-01','2028-12-31')""",
    )
    reject(
        "23514",
        """INSERT INTO academic_years(institution_id,year,start_date,end_date)
        VALUES (:tenant,2028,'2028-12-31','2028-01-01')""",
    )
    reject(
        "23514",
        """INSERT INTO academic_years(institution_id,year,start_date,end_date,status)
        VALUES (:tenant,2029,'2029-01-01','2029-12-31','abierto')""",
    )
    execute(
        """INSERT INTO academic_years(institution_id,id,year,start_date,end_date)
        VALUES (:tenant,:id,2027,'2027-01-01','2027-12-31')""",
        id=other_year,
    )
    execute(
        """INSERT INTO grade_levels(institution_id,id,name,order_index)
        VALUES (:tenant,:id,'Sexto',6)""",
        id=grade_id,
    )
    reject(
        "23505",
        """INSERT INTO grade_levels(institution_id,name,order_index)
        VALUES (:tenant,'Sexto',7)""",
    )
    reject(
        "23514",
        """INSERT INTO grade_levels(institution_id,name,order_index)
        VALUES (:tenant,'Séptimo',-1)""",
    )
    execute(
        """INSERT INTO grade_levels(institution_id,id,name,order_index)
        VALUES (:tenant,:id,'Séptimo',7)""",
        id=grade2,
    )
    execute(
        """INSERT INTO subjects(institution_id,id,code,name)
        VALUES (:tenant,:id,'MAT','Matemáticas')""",
        id=subject_id,
    )
    reject(
        "23505",
        """INSERT INTO subjects(institution_id,code,name)
        VALUES (:tenant,'MAT','Otra')""",
    )
    reject(
        "23514",
        """INSERT INTO subjects(institution_id,code,name,status)
        VALUES (:tenant,'FIS','Física','archivada')""",
    )

    period = """INSERT INTO academic_periods
        (institution_id,academic_year_id,name,start_date,end_date,weight_percent)
        VALUES (:tenant,:year,:name,:start,:end,:weight) RETURNING id"""
    period_id = execute(
        period,
        year=year_id,
        name="P1",
        start="2026-01-01",
        end="2026-04-30",
        weight="40.00",
    ).scalar_one()
    reject(
        "23505",
        period,
        year=year_id,
        name="P1",
        start="2026-05-01",
        end="2026-06-30",
        weight="10",
    )
    reject(
        "23P01",
        period,
        year=year_id,
        name="P2",
        start="2026-04-30",
        end="2026-08-31",
        weight="30",
    )
    reject(
        "23514",
        period,
        year=year_id,
        name="Peso alto",
        start="2026-05-01",
        end="2026-06-30",
        weight="100.01",
    )
    reject(
        "23514",
        period,
        year=year_id,
        name="Peso escala",
        start="2026-05-01",
        end="2026-06-30",
        weight="40.123",
    )
    reject(
        "23514",
        period,
        year=year_id,
        name="Fechas",
        start="2026-05-01",
        end="2026-04-30",
        weight="10",
    )
    reject(
        "23503",
        period,
        year=uuid4(),
        name="Otro tenant",
        start="2026-05-01",
        end="2026-06-30",
        weight="10",
    )
    inactive_period = execute(
        """INSERT INTO academic_periods
        (institution_id,academic_year_id,name,start_date,end_date,weight_percent,status)
        VALUES (:tenant,:year,'Inactivo','2026-01-01','2026-12-31',100,'inactive')
        RETURNING id""",
        year=year_id,
    ).scalar_one()
    assert inactive_period
    # Un periodo inactivo puede solaparse con los vigentes por la exclusión parcial.
    execute(
        """INSERT INTO academic_periods
        (institution_id,academic_year_id,name,start_date,end_date,weight_percent,status)
        VALUES (:tenant,:year,'P2','2026-05-01','2026-08-31',30,'planned')""",
        year=year_id,
    )
    reject(
        "23514",
        """INSERT INTO academic_periods
        (institution_id,academic_year_id,name,start_date,end_date,weight_percent,version)
        VALUES (:tenant,:year,'Versión','2026-09-01','2026-10-01',10,0)""",
        year=year_id,
    )
    reject(
        "23514",
        "UPDATE academic_periods SET status='otro' WHERE id=:id",
        id=period_id,
    )

    group = """INSERT INTO groups
        (institution_id,id,name,academic_year_id,shift_id,grade_level_id)
        VALUES (:tenant,:id,:name,:year,:shift,:grade) RETURNING id"""
    execute(group, id=uuid4(), name="6 A", year=year_id, shift=shift, grade=grade_id)
    reject(
        "23505",
        group,
        id=uuid4(),
        name="6 A",
        year=year_id,
        shift=shift,
        grade=grade_id,
    )
    reject(
        "23503",
        group,
        id=uuid4(),
        name="6 B",
        year=uuid4(),
        shift=shift,
        grade=grade_id,
    )
    reject(
        "23514",
        "UPDATE groups SET status='archivado' WHERE institution_id=:tenant AND name='6 A'",
    )
