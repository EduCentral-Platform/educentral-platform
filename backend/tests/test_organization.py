"""Integridad y aislamiento de EDU-15 en PostgreSQL."""

from uuid import uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, OperationalError

from educentral.database import SessionLocal, set_tenant_context
from educentral.db.seed_organization import seed_organization
from educentral.models import Campus, Institution, Shift


@pytest.fixture
def catalogs():
    with SessionLocal() as db:
        try:
            db.execute(text("SELECT 1"))
        except OperationalError:
            pytest.skip("Se requiere PostgreSQL para EDU-15")
        tenants = [uuid4(), uuid4()]
        for tenant, color in zip(tenants, ("#123456", "#567890"), strict=True):
            db.add(Institution(id=tenant, slug=str(tenant), name="Colegio", primary_color=color))
            db.flush()
            seed_organization(db, tenant)
            seed_organization(db, tenant)
        yield db, *tenants
        # Session.close revierte toda la transacción, incluidas las escrituras de prueba.


def reject(db, code, statement, **params):
    with pytest.raises(DBAPIError) as error, db.begin_nested():
        db.execute(text(statement), params)
    assert error.value.orig.sqlstate == code


def campus(db, tenant):
    set_tenant_context(db, tenant)
    return db.scalars(select(Campus.id).where(Campus.institution_id == tenant)).one()


def test_catalogs_and_brand(catalogs):
    db, north, south = catalogs
    assert campus(db, north) != campus(db, south)
    for tenant, color in [(north, "#123456"), (south, "#567890")]:
        cid = campus(db, tenant)
        assert db.execute(text("SELECT id,primary_color FROM institution_settings")).one() == (
            tenant,
            color,
        )
        assert db.scalars(
            select(Shift.name)
            .where(Shift.institution_id == tenant, Shift.campus_id == cid)
            .order_by(Shift.start_time)
        ).all() == ["Mañana", "Tarde"]
        assert (
            db.execute(
                text("UPDATE institution_settings SET name='X' WHERE id=:other"),
                {"other": south if tenant == north else north},
            ).rowcount
            == 0
        )
        reject(db, "23514", "UPDATE institution_settings SET primary_color='red'")
    reject(db, "23505", "UPDATE institution_settings SET slug=:slug", slug=str(north))


def test_integrity(catalogs):
    db, north, south = catalogs
    foreign = campus(db, south)
    local = campus(db, north)
    add = "INSERT INTO campuses(institution_id,name) VALUES (:tenant,:name)"
    reject(db, "23505", add, tenant=north, name="PRINCIPAL")
    reject(db, "23514", add, tenant=north, name=" ")
    reject(db, "23514", "UPDATE campuses SET status='invalid' WHERE id=:id", id=local)
    reject(db, "23503", "DELETE FROM campuses WHERE id=:id", id=local)
    insert = """INSERT INTO shifts(institution_id,campus_id,name,start_time,end_time)
              VALUES (:tenant,:cid,:name,'08:00',:finish)"""
    params = dict(tenant=north, cid=local, name="Tarde", finish="09:00")
    reject(db, "23505", insert, **params)
    reject(db, "23503", insert, **{**params, "cid": foreign})
    reject(db, "23514", insert, **{**params, "name": "Noche", "finish": "08:00"})
    reject(db, "23514", insert, **{**params, "name": "Noche", "finish": "07:00"})
    other = db.scalar(text(add + " RETURNING id"), {"tenant": north, "name": "Segunda"})
    db.execute(text(insert), {**params, "cid": other})


def test_forced_row_security(catalogs):
    db, north, south = catalogs
    if db.scalar(text("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname=current_user")):
        pytest.skip("Para validar RLS use un rol NOSUPERUSER NOBYPASSRLS")
    foreign = campus(db, south)
    set_tenant_context(db, north)
    for model in (Campus, Shift):
        assert set(db.scalars(select(model.institution_id))) == {north}
    assert (
        db.execute(text("UPDATE campuses SET name='X' WHERE id=:id"), {"id": foreign}).rowcount == 0
    )
    reject(db, "42501", "INSERT INTO campuses(institution_id,name) VALUES (:id,'X')", id=south)
    reject(db, "42501", "UPDATE shifts SET institution_id=:id", id=south)
    db.execute(text("SELECT set_config('app.institution_id','',true)"))
    for table in ("campuses", "shifts", "institution_settings"):
        assert db.scalar(text(f"SELECT count(*) FROM {table}")) == 0
