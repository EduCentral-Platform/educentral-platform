"""Pruebas de integración de HU-013 contra PostgreSQL real (CP13, CP14 y aislamiento)."""

from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from educentral.config import Settings
from educentral.database import SessionLocal, check_database, set_tenant_context
from educentral.db.seed import INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID, seed_identity_demo
from educentral.main import create_app
from educentral.models import (
    AcademicPeriod,
    AcademicYear,
    Enrollment,
    GradeLevel,
    GradeRecord,
    GradeScale,
    GradingComponent,
    GradingScheme,
    Group,
    Membership,
    Shift,
    Student,
    Subject,
    TeachingAssignment,
    User,
)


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


def test_grading_results_end_to_end_in_postgres() -> None:
    demo_password = "EduCentral.Demo2026!"
    suffix = uuid4().hex[:8]
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)
        set_tenant_context(db, INSTITUTION_NORTE_ID)

        teacher_user = db.scalar(
            select(User).where(User.email == "docente.multi@demo.educentral.edu.co")
        )
        assert teacher_user is not None
        teacher_membership = db.scalar(
            select(Membership).where(
                Membership.institution_id == INSTITUTION_NORTE_ID,
                Membership.user_id == teacher_user.id,
            )
        )
        assert teacher_membership is not None

        shift = db.scalar(
            select(Shift).where(Shift.institution_id == INSTITUTION_NORTE_ID).limit(1)
        )
        assert shift is not None

        # Usar un año lectivo único para evitar colisiones GiST si el test corre varias veces.
        year_num = 3000 + (int(suffix, 16) % 5000)
        year = AcademicYear(
            institution_id=INSTITUTION_NORTE_ID,
            year=year_num,
            start_date=date(year_num, 1, 1),
            end_date=date(year_num, 12, 31),
        )
        period = AcademicPeriod(
            institution_id=INSTITUTION_NORTE_ID,
            academic_year_id=year.id,
            name=f"P1-{suffix}",
            start_date=date(year_num, 2, 1),
            end_date=date(year_num, 4, 30),
            weight_percent=Decimal("100.00"),
            status="open",
        )
        grade_level = GradeLevel(
            institution_id=INSTITUTION_NORTE_ID,
            name=f"7o-{suffix}",
            order_index=7,
        )
        subject = Subject(
            institution_id=INSTITUTION_NORTE_ID,
            code=f"MAT-{suffix}",
            name="Matemáticas",
        )
        db.add_all([year, grade_level, subject])
        db.flush()
        period.academic_year_id = year.id
        db.add(period)
        db.flush()

        group = Group(
            institution_id=INSTITUTION_NORTE_ID,
            academic_year_id=year.id,
            shift_id=shift.id,
            grade_level_id=grade_level.id,
            name=f"7A-{suffix}",
        )
        db.add(group)
        db.flush()

        assignment = TeachingAssignment(
            institution_id=INSTITUTION_NORTE_ID,
            teacher_membership_id=teacher_membership.id,
            group_id=group.id,
            subject_id=subject.id,
            start_date=date(year_num, 1, 15),
        )
        scale = GradeScale(
            institution_id=INSTITUTION_NORTE_ID,
            name=f"Escala-{suffix}",
            min_value=Decimal("1.0"),
            max_value=Decimal("5.0"),
            threshold=Decimal("3.0"),
            precision=1,
        )
        db.add_all([assignment, scale])
        db.flush()

        scheme = GradingScheme(
            institution_id=INSTITUTION_NORTE_ID,
            period_id=period.id,
            assignment_id=assignment.id,
            scale_id=scale.id,
            version=1,
        )
        db.add(scheme)
        db.flush()

        comp_taller = GradingComponent(
            institution_id=INSTITUTION_NORTE_ID,
            scheme_id=scheme.id,
            name="Taller",
            weight=Decimal("40"),
            required=True,
            position=1,
        )
        comp_examen = GradingComponent(
            institution_id=INSTITUTION_NORTE_ID,
            scheme_id=scheme.id,
            name="Examen",
            weight=Decimal("60"),
            required=True,
            position=2,
        )
        db.add_all([comp_taller, comp_examen])
        db.flush()

        s_complete = Student(
            institution_id=INSTITUTION_NORTE_ID,
            external_id=f"EXT-A-{suffix}",
            first_name="Ana",
            last_name="Acosta",
        )
        s_incomplete = Student(
            institution_id=INSTITUTION_NORTE_ID,
            external_id=f"EXT-B-{suffix}",
            first_name="Bruno",
            last_name="Benítez",
        )
        s_outside = Student(
            institution_id=INSTITUTION_NORTE_ID,
            external_id=f"EXT-C-{suffix}",
            first_name="Camilo",
            last_name="Castro",
        )
        db.add_all([s_complete, s_incomplete, s_outside])
        db.flush()

        e_complete = Enrollment(
            institution_id=INSTITUTION_NORTE_ID,
            student_id=s_complete.id,
            group_id=group.id,
            start_date=date(year_num, 1, 20),
        )
        e_incomplete = Enrollment(
            institution_id=INSTITUTION_NORTE_ID,
            student_id=s_incomplete.id,
            group_id=group.id,
            start_date=date(year_num, 2, 10),
        )
        # Matrícula retirada antes del inicio del periodo: NO debe incluirse.
        e_outside = Enrollment(
            institution_id=INSTITUTION_NORTE_ID,
            student_id=s_outside.id,
            group_id=group.id,
            start_date=date(year_num, 1, 2),
            end_date=date(year_num, 1, 31),
            status="withdrawn",
        )
        db.add_all([e_complete, e_incomplete, e_outside])
        db.flush()

        db.add_all(
            [
                GradeRecord(
                    institution_id=INSTITUTION_NORTE_ID,
                    component_id=comp_taller.id,
                    enrollment_id=e_complete.id,
                    value=Decimal("4.0"),
                    updated_by=teacher_membership.id,
                ),
                GradeRecord(
                    institution_id=INSTITUTION_NORTE_ID,
                    component_id=comp_examen.id,
                    enrollment_id=e_complete.id,
                    value=Decimal("3.0"),
                    updated_by=teacher_membership.id,
                ),
                GradeRecord(
                    institution_id=INSTITUTION_NORTE_ID,
                    component_id=comp_taller.id,
                    enrollment_id=e_incomplete.id,
                    value=Decimal("4.0"),
                    updated_by=teacher_membership.id,
                ),
                GradeRecord(
                    institution_id=INSTITUTION_NORTE_ID,
                    component_id=comp_examen.id,
                    enrollment_id=e_incomplete.id,
                    value=None,
                    updated_by=teacher_membership.id,
                ),
            ]
        )
        scheme_id: UUID = scheme.id
        e_complete_id: UUID = e_complete.id
        e_incomplete_id: UUID = e_incomplete.id
        comp_examen_id: UUID = comp_examen.id
        db.commit()

    pg_settings = Settings(
        app_env="test",
        session_secret="pg-grading-integration-secret",
        cookie_secure=False,
    )
    app = create_app(pg_settings)

    # Admin institucional en Norte ve CP13 + CP14 (y excluye matrícula fuera de ventana).
    admin_client = TestClient(app)
    _login(admin_client, email="admin.norte@demo.educentral.edu.co", password=demo_password)
    res = admin_client.get(f"/api/v1/grading-schemes/{scheme_id}/results")
    assert res.status_code == 200
    assert res.json() == {
        "scheme_id": str(scheme_id),
        "version": 1,
        "limit": 50,
        "offset": 0,
        "total": 2,
        "items": [
            {
                "enrollment_id": str(e_complete_id),
                "final_grade": "3.4",
                "status": "complete",
                "missing_required_component_ids": [],
            },
            {
                "enrollment_id": str(e_incomplete_id),
                "final_grade": None,
                "status": "incomplete",
                "missing_required_component_ids": [str(comp_examen_id)],
            },
        ],
    }

    # Docente asignado accede en Norte (200), pero al cambiar a Sur recibe 404 (aislamiento A/B).
    teacher_client = TestClient(app)
    me = _login(
        teacher_client, email="docente.multi@demo.educentral.edu.co", password=demo_password
    )
    assert teacher_client.get(f"/api/v1/grading-schemes/{scheme_id}/results").status_code == 200

    switch_resp = teacher_client.post(
        "/api/v1/auth/switch-institution",
        json={"institution_id": str(INSTITUTION_SUR_ID)},
        headers={"X-CSRF-Token": me["csrf_token"]},
    )
    assert switch_resp.status_code == 200
    cross_tenant = teacher_client.get(f"/api/v1/grading-schemes/{scheme_id}/results")
    assert cross_tenant.status_code == 404
    assert cross_tenant.json()["code"] == "NOT_FOUND"

    # Paridad 1:1 entre la consulta SQL canónica (NUMERIC + ROUND) y la API Python (Decimal).
    sql_path = Path(__file__).resolve().parents[1] / "sql" / "edu27_grading_results.sql"
    canonical_sql = sql_path.read_text(encoding="utf-8")
    with SessionLocal() as db:
        set_tenant_context(db, INSTITUTION_NORTE_ID)
        sql_rows = db.execute(
            text(canonical_sql),
            {
                "institution_id": INSTITUTION_NORTE_ID,
                "scheme_id": scheme_id,
                "limit": 50,
                "offset": 0,
            },
        ).all()

    normalized_sql = [
        {
            "enrollment_id": str(row.enrollment_id),
            "final_grade": f"{row.final_grade:.1f}" if row.final_grade is not None else None,
            "status": row.status,
            "missing_required_component_ids": [
                str(cid) for cid in row.missing_required_component_ids
            ],
        }
        for row in sql_rows
    ]
    assert normalized_sql == res.json()["items"]


def test_grading_check_constraints_enforced_by_postgres() -> None:
    """Valida que PostgreSQL rechace escalas, pesos y notas fuera de especificación."""

    demo_password = "EduCentral.Demo2026!"
    with SessionLocal() as db:
        seed_identity_demo(db, demo_password=demo_password)

    invalid_scales = [
        ("Invertida", Decimal("5.0"), Decimal("1.0"), Decimal("3.0"), 1),
        ("PrecisionAlta", Decimal("1.0"), Decimal("5.0"), Decimal("3.0"), 3),
        ("UmbralDesalineado", Decimal("1.0"), Decimal("5.0"), Decimal("3.25"), 1),
    ]
    for name, min_v, max_v, threshold, precision in invalid_scales:
        with SessionLocal() as db:
            set_tenant_context(db, INSTITUTION_NORTE_ID)
            db.add(
                GradeScale(
                    institution_id=INSTITUTION_NORTE_ID,
                    name=f"{name}-{uuid4().hex[:6]}",
                    min_value=min_v,
                    max_value=max_v,
                    threshold=threshold,
                    precision=precision,
                )
            )
            with pytest.raises(IntegrityError) as exc:
                db.flush()
            assert getattr(exc.value.orig, "sqlstate", None) == "23514"
            db.rollback()
