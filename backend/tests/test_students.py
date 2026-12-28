from uuid import NAMESPACE_URL, uuid4, uuid5

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from educentral.api.deps import get_db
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


def add_group(db, tenant, gid, name):
    set_tenant_context(db, tenant)
    shift = db.execute(
        text("SELECT id FROM shifts WHERE institution_id=:tenant ORDER BY id LIMIT 1"),
        dict(tenant=tenant),
    ).scalar_one()
    year_id = uuid5(NAMESPACE_URL, f"test-year:{tenant}")
    grade_id = uuid5(NAMESPACE_URL, f"test-grade:{tenant}")
    db.execute(
        text(
            """INSERT INTO academic_years
            (institution_id,id,year,start_date,end_date)
            VALUES (:tenant,:id,1900,'1900-01-01','9999-12-31')
            ON CONFLICT DO NOTHING"""
        ),
        dict(tenant=tenant, id=year_id),
    )
    db.execute(
        text(
            """INSERT INTO grade_levels(institution_id,id,name,order_index)
            VALUES (:tenant,:id,'Grado base',0) ON CONFLICT DO NOTHING"""
        ),
        dict(tenant=tenant, id=grade_id),
    )
    db.execute(
        text(
            """INSERT INTO groups
            (institution_id,id,name,academic_year_id,shift_id,grade_level_id)
            VALUES (:tenant,:gid,:name,:year_id,:shift,:grade_id)"""
        ),
        dict(
            tenant=tenant,
            gid=gid,
            name=name,
            year_id=year_id,
            shift=shift,
            grade_id=grade_id,
        ),
    )


def test_student_lifecycle(db):
    def session():
        with Session(
            db, join_transaction_mode="create_savepoint", expire_on_commit=False, autoflush=False
        ) as current:
            yield current

    app = create_app(
        Settings(
            app_env="test", cookie_secure=False, session_secret="students-integration-test-secret"
        )
    )
    app.dependency_overrides[get_db] = session

    def login(name):
        client = TestClient(app)
        csrf = client.get("/api/v1/auth/csrf").json()["csrf_token"]
        response = client.post(
            "/api/v1/auth/login",
            json={"email": name + "@demo.educentral.edu.co", "password": PASSWORD},
            headers={"X-CSRF-Token": csrf},
        )
        assert response.status_code == 200, response.text
        client.headers.update({"X-CSRF-Token": response.json()["csrf_token"]})
        return client

    path = "/api/v1/students"
    assert TestClient(app).get(path).status_code == 401
    north, south = uuid4(), uuid4()
    add_group(db, NORTH, north, "6 A")
    add_group(db, SOUTH, south, "6 A")
    client, other = login("admin.norte"), login("docente.multi")
    assert other.get(path).status_code == 403
    assert client.post(path, json={}, headers={"X-CSRF-Token": "invalid"}).status_code == 403
    db.execute(
        text("""INSERT INTO membership_roles(institution_id,membership_id,role_id)
      SELECT m.institution_id,m.id,r.id FROM memberships m
      JOIN roles r ON m.institution_id=r.institution_id
      JOIN users u ON u.id=m.user_id WHERE m.institution_id=:tenant AND r.system_code='admin'
      AND u.email='docente.multi@demo.educentral.edu.co' ON CONFLICT DO NOTHING"""),
        dict(tenant=SOUTH),
    )
    switched = other.post("/api/v1/auth/switch-institution", json={"institution_id": str(SOUTH)})
    other.headers.update({"X-CSRF-Token": switched.json()["csrf_token"]})
    data = dict(external_id=str(uuid4()), first_name="Ana", last_name="López", status="active")
    result = client.post(path, json=data)
    assert result.status_code == 201, result.text
    student = path + "/" + result.json()["id"]
    assert other.get(student).status_code == 404
    assert other.delete(student).status_code == 404
    assert other.post(path, json=data).status_code == 201
    assert client.post(path, json={**data, "institution_id": str(uuid4())}).status_code == 422
    assert client.post(path, json=data).status_code == 409
    assert client.patch(student, json={**data, "first_name": "Andrea"}).status_code == 200
    enrollments = "/api/v1/enrollments"
    entry = dict(student_id=result.json()["id"], group_id=str(north), start_date="2020-01-01")
    assert client.post(enrollments, json={**entry, "group_id": str(south)}).status_code == 404
    assert client.post(enrollments, json={**entry, "end_date": "2019-01-01"}).status_code == 422
    row = client.post(enrollments, json=entry)
    assert row.status_code == 201, row.text
    enrollment = enrollments + "/" + row.json()["id"]
    assert client.patch(enrollment, json={"end_date": "2021-01-01"}).status_code == 200
    assert client.post(enrollments, json={**entry, "start_date": "2021-01-01"}).status_code == 409
    current = client.post(enrollments, json={**entry, "start_date": "2021-01-02"})
    assert current.status_code == 201
    assert any(
        s["external_id"] == data["external_id"] and s["current_group"]
        for s in client.get(path).json()["items"]
    )
    assert client.get(enrollment).status_code == 200
    assert other.get(enrollment).status_code == 404
    assert client.get(path, params={"limit": 101}).status_code == 422
    assert (
        client.get(enrollments, params={"group_id": str(north), "at": "2021-01-01"}).json()["total"]
        == 1
    )
    assert client.delete(student).status_code == 204
    assert client.post(enrollments, json=entry).status_code == 409
    detail = client.get(student + "/roster").json()
    assert detail["student"]["status"] == "inactive"
    assert len(detail["enrollments"]) == 4
    versions = [row["history_id"] for row in detail["enrollments"] if row["changed_at"]]
    assert len(set(versions)) == 2 and all(isinstance(v, str) for v in versions)
    assert sum(bool(e["changed_at"]) for e in detail["enrollments"]) == 2
    assert client.patch(student, json=data).status_code == 200
    assert client.patch(enrollment, json={"status": "withdrawn"}).status_code == 200
    assert (
        len(client.get(enrollments, params={"student_id": result.json()["id"]}).json()["items"])
        == 2
    )
    assert other.patch(enrollment, json={"status": "withdrawn"}).status_code == 404


def test_edu19_database_guards(db):
    """Verifica PostgreSQL directamente sin depender de las validaciones HTTP."""
    from sqlalchemy.exc import IntegrityError

    tenant, group, other_group, sid = NORTH, uuid4(), uuid4(), uuid4()
    add_group(db, SOUTH, other_group, "Otro")
    add_group(db, tenant, group, "6 A")
    params = {"tenant": tenant, "gid": group, "sid": sid}

    def execute(sql, **values):
        return db.execute(text(sql), {**params, **values})

    def reject(code, sql, **values):
        with pytest.raises(IntegrityError) as err, db.begin_nested():
            execute(sql, **values)
        assert err.value.orig.sqlstate == code

    insert = """INSERT INTO students(id,institution_id,external_id,first_name,last_name)
                VALUES (:sid,:tenant,:external,'Ana','Pérez')"""
    execute(insert, external="E19")
    reject("23505", insert, sid=uuid4(), external="E19")
    reject("23514", insert, sid=uuid4(), external=" E19")
    reject("23514", "UPDATE students SET status='other' WHERE id=:sid")
    enroll = """INSERT INTO enrollments(institution_id,student_id,group_id,start_date,end_date)
              VALUES (:tenant,:sid,:gid,current_date+:start,current_date+:finish) RETURNING id"""
    reject("23503", enroll, gid=other_group, start=0, finish=1)
    reject("23514", enroll, start=2, finish=1)
    eid = execute(enroll, start=0, finish=1).scalar_one()
    reject("23P01", enroll, start=1, finish=2)
    execute(enroll, start=2, finish=5)
    execute("UPDATE enrollments SET end_date=current_date WHERE id=:eid", eid=eid)
    execute("UPDATE enrollments SET status='withdrawn' WHERE id=:eid", eid=eid)
    execute("UPDATE enrollments SET status=status WHERE id=:eid", eid=eid)
    versions = execute(
        """SELECT history_id,end_date-current_date,status
                        FROM enrollment_history WHERE id=:eid ORDER BY history_id""",
        eid=eid,
    ).all()
    assert [row[1:] for row in versions] == [(1, "active"), (0, "active")]
    assert versions[0][0] < versions[1][0]
    reject("23514", "DELETE FROM students WHERE id=:sid")
    reject("23514", "DELETE FROM enrollments WHERE id=:eid", eid=eid)
    reject("23514", "DELETE FROM enrollment_history WHERE id=:eid", eid=eid)
    reject("23514", "UPDATE enrollment_history SET status='withdrawn' WHERE id=:eid", eid=eid)
