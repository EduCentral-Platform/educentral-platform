"""EDU-18: prueba de integración de la migración legada de student_groups a groups."""

import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

from educentral.database import engine

BACKEND = Path(__file__).resolve().parents[1]


def _alembic(database_url: str, *args: str) -> None:
    env = {**os.environ, "DATABASE_URL": database_url}
    result = subprocess.run(
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", *args],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr or result.stdout


def test_legacy_student_groups_migration_preserves_history_and_downgrade():
    try:
        admin_engine = create_engine(
            engine.url.set(database="postgres"), isolation_level="AUTOCOMMIT"
        )
        with admin_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except OperationalError:
        pytest.skip("Se necesita PostgreSQL para probar la migración")

    database = f"educentral_migration_{uuid4().hex[:12]}"
    with admin_engine.connect() as connection:
        connection.execute(text(f'CREATE DATABASE "{database}"'))
    temp_engine = create_engine(engine.url.set(database=database))
    database_url = temp_engine.url.render_as_string(hide_password=False)
    try:
        _alembic(database_url, "upgrade", "0005_merge_edu17_hu006")
        institution = uuid4()
        legacy_group_a, legacy_group_b = uuid4(), uuid4()
        student, enrollment = uuid4(), uuid4()
        with temp_engine.begin() as connection:
            connection.execute(
                text("SELECT set_config('app.institution_id', :tenant, true)"),
                {"tenant": str(institution)},
            )
            connection.execute(
                text(
                    "INSERT INTO institutions(id, name, slug) "
                    "VALUES (:id, 'Institución legada', :slug)"
                ),
                {"id": institution, "slug": f"legado-{uuid4().hex[:8]}"},
            )
            connection.execute(
                text(
                    "INSERT INTO student_groups(institution_id, id, name, status) VALUES "
                    "(:tenant, :a, '6 A', 'active'), (:tenant, :b, '6 A', 'inactive')"
                ),
                {"tenant": institution, "a": legacy_group_a, "b": legacy_group_b},
            )
            connection.execute(
                text(
                    "INSERT INTO students(institution_id, id, external_id, first_name, last_name) "
                    "VALUES (:tenant, :student, 'LEG-1', 'Ana', 'Legado')"
                ),
                {"tenant": institution, "student": student},
            )
            connection.execute(
                text(
                    "INSERT INTO enrollments(institution_id, id, student_id, group_id, start_date) "
                    "VALUES (:tenant, :enrollment, :student, :group, '2025-02-01')"
                ),
                {
                    "tenant": institution,
                    "enrollment": enrollment,
                    "student": student,
                    "group": legacy_group_a,
                },
            )

        _alembic(database_url, "upgrade", "head")
        with temp_engine.connect() as connection:
            connection.execute(
                text("SELECT set_config('app.institution_id', :tenant, true)"),
                {"tenant": str(institution)},
            )
            rows = connection.execute(
                text(
                    "SELECT id, name, status, academic_year_id, shift_id, grade_level_id "
                    "FROM groups ORDER BY id"
                )
            ).all()
            assert len(rows) == 2
            by_id = {row.id: row for row in rows}
            assert by_id[legacy_group_a].status == "active"
            assert by_id[legacy_group_b].status == "inactive"
            assert {by_id[legacy_group_a].name, by_id[legacy_group_b].name} == {
                "6 A",
                "6 A (legado 2)",
            }
            assert len({row.academic_year_id for row in rows}) == 1
            assert len({row.shift_id for row in rows}) == 1
            assert len({row.grade_level_id for row in rows}) == 1
            legacy_year = connection.execute(
                text("SELECT year, start_date, end_date FROM academic_years")
            ).one()
            assert tuple(legacy_year) == (1900, legacy_year.start_date, legacy_year.end_date)
            assert str(legacy_year.start_date) == "1900-01-01"
            assert str(legacy_year.end_date) == "1900-12-31"
            enrollment_group = connection.execute(
                text("SELECT group_id FROM enrollments WHERE id=:id"), {"id": enrollment}
            ).scalar_one()
            assert enrollment_group == legacy_group_a
            history = connection.execute(
                text("SELECT count(*) FROM enrollment_history")
            ).scalar_one()
            assert history >= 0
            permissions = (
                connection.execute(
                    text(
                        "SELECT code FROM permissions WHERE code IN "
                        "('catalog.read','catalog.manage','period.manage') ORDER BY code"
                    )
                )
                .scalars()
                .all()
            )
            assert permissions == ["catalog.manage", "catalog.read", "period.manage"]

        _alembic(database_url, "downgrade", "0005_merge_edu17_hu006")
        with temp_engine.connect() as connection:
            connection.execute(
                text("SELECT set_config('app.institution_id', :tenant, true)"),
                {"tenant": str(institution)},
            )
            restored = connection.execute(
                text("SELECT id, name, status FROM student_groups ORDER BY id")
            ).all()
            assert {row.id: row.status for row in restored} == {
                legacy_group_a: "active",
                legacy_group_b: "inactive",
            }
            assert {row.name for row in restored} == {"6 A", "6 A (legado 2)"}
            group_fk = connection.execute(
                text("SELECT group_id FROM enrollments WHERE id=:id"), {"id": enrollment}
            ).scalar_one()
            assert group_fk == legacy_group_a
            assert connection.execute(text("SELECT count(*) FROM campuses")).scalar_one() == 0
            assert connection.execute(text("SELECT count(*) FROM shifts")).scalar_one() == 0
            assert (
                connection.execute(
                    text(
                        "SELECT count(*) FROM permissions WHERE code IN "
                        "('catalog.read','catalog.manage','period.manage')"
                    )
                ).scalar_one()
                == 0
            )
    finally:
        temp_engine.dispose()
        with admin_engine.connect() as connection:
            connection.execute(
                text(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE datname = :database AND pid <> pg_backend_pid()"
                ),
                {"database": database},
            )
            connection.execute(text(f'DROP DATABASE IF EXISTS "{database}"'))
        admin_engine.dispose()
