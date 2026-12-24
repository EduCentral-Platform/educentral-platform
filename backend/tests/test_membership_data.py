"""EDU-17. Comprobaciones de integridad directamente en PostgreSQL."""

from uuid import uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError, OperationalError

from educentral.database import SessionLocal, set_tenant_context
from educentral.models import Institution, Membership, MembershipRole, Role, User


def add_user(db, tenant):
    user = User(
        email=f"{uuid4()}@example.org", full_name="Prueba de integridad", password_hash="synthetic"
    )
    db.add(user)
    db.flush()
    member = Membership(institution_id=tenant, user_id=user.id)
    db.add(member)
    db.flush()
    return member


def setup_tenant(db):
    tenant = uuid4()
    db.add(Institution(id=tenant, name="Test", slug=str(tenant)))
    db.flush()
    set_tenant_context(db, tenant)
    member = add_user(db, tenant)
    role = Role(institution_id=tenant, name="Administrador", is_system=True, system_code="admin")
    db.add(role)
    db.flush()
    db.add(MembershipRole(institution_id=tenant, membership_id=member.id, role_id=role.id))
    db.flush()
    return tenant, member, role.id


@pytest.fixture
def catalog():
    with SessionLocal() as db:
        try:
            db.execute(text("SELECT 1"))
        except OperationalError:
            pytest.skip("EDU-17 requiere PostgreSQL")
        yield db, *setup_tenant(db)


def reject(db, code, sql, **params):
    with pytest.raises(DBAPIError) as error, db.begin_nested():
        db.execute(text(sql), params)
    assert error.value.orig.sqlstate == code
    return error.value.orig.diag.constraint_name


def test_identity_and_cross_tenant_roles(catalog):
    db, tenant, admin, role = catalog
    other, _, foreign = setup_tenant(db)
    db.add(Membership(institution_id=other, user_id=admin.user_id))
    db.flush()
    set_tenant_context(db, tenant)
    assert db.execute(text("SELECT id,role_ids FROM institution_members")).one() == (
        admin.id,
        [role],
    )
    email = db.scalar(select(User.email).where(User.id == admin.user_id))
    insert = "INSERT INTO users(email,full_name,password_hash) VALUES (:email,'Test','synthetic')"
    reject(db, "23505", insert, email=email.upper())
    reject(db, "23514", insert, email=" " + email)
    reject(
        db,
        "23505",
        "INSERT INTO memberships(institution_id,user_id) VALUES (:t,:u)",
        t=tenant,
        u=admin.user_id,
    )
    assign = """INSERT INTO membership_roles(institution_id,membership_id,role_id)
              VALUES (:t,:m,:r)"""
    reject(db, "23503", assign, t=tenant, m=admin.id, r=foreign)
    reject(db, "23505", assign, t=tenant, m=admin.id, r=role)
    db.execute(text("SELECT set_config('app.institution_id','',true)"))
    assert db.scalar(text("SELECT count(*) FROM institution_members")) == 0


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE memberships SET status='inactive' WHERE institution_id=:t AND id=:m",
        "DELETE FROM membership_roles WHERE institution_id=:t AND membership_id=:m",
        "UPDATE roles SET status='inactive' WHERE institution_id=:t AND id=:r",
        "UPDATE roles SET system_code='former' WHERE institution_id=:t AND id=:r",
        "UPDATE users SET status='locked' WHERE id=:u",
        "UPDATE users SET status='inactive' WHERE id=:u",
    ],
)
def test_last_admin(catalog, statement):
    db, tenant, admin, role = catalog
    assert (
        reject(db, "23514", statement, t=tenant, m=admin.id, r=role, u=admin.user_id)
        == "last_admin"
    )
    assert (
        db.scalar(
            text("SELECT count(*) FROM membership_events WHERE membership_id=:m"), {"m": admin.id}
        )
        == 0
    )


def test_replacement_and_history(catalog):
    db, tenant, admin, role = catalog
    replacement = add_user(db, tenant)
    db.add(MembershipRole(institution_id=tenant, membership_id=replacement.id, role_id=role))
    db.flush()
    db.execute(
        text("SELECT set_config('app.actor_user_id',:actor,true)"),
        {"actor": str(replacement.user_id)},
    )
    for status in ("inactive", "inactive", "active", "inactive"):
        db.execute(
            text("UPDATE memberships SET status=:status WHERE institution_id=:t AND id=:m"),
            {"t": tenant, "m": admin.id, "status": status},
        )
    query = text("""SELECT status,actor_user_id FROM membership_events
                  WHERE membership_id=:m ORDER BY occurred_at""")
    assert db.execute(query, {"m": admin.id}).all() == [
        (s, replacement.user_id) for s in ("inactive", "active", "inactive")
    ]
    reject(
        db,
        "23514",
        "DELETE FROM memberships WHERE institution_id=:t AND id=:m",
        t=tenant,
        m=admin.id,
    )
    reject(db, "23514", "UPDATE users SET status='locked' WHERE id=:u", u=replacement.user_id)
    if not db.scalar(
        text("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname=current_user")
    ):
        set_tenant_context(db, uuid4())
        assert not db.execute(query, {"m": admin.id}).all()


def test_deactivation_revokes_only_local_session(catalog):
    db, north, admin, _ = catalog
    south, _, _ = setup_tenant(db)
    member = add_user(db, north)
    db.add(Membership(institution_id=south, user_id=member.user_id))
    db.flush()
    for tenant in (north, south):
        db.execute(
            text("""INSERT INTO auth_sessions
          (user_id,active_institution_id,token_hash,csrf_hash,expires_at)
          VALUES (:user,:tenant,:token,:csrf,now()+interval '1 hour')"""),
            dict(
                user=member.user_id, tenant=tenant, token=uuid4().bytes * 2, csrf=uuid4().bytes * 2
            ),
        )
    set_tenant_context(db, north)
    db.execute(
        text("SELECT set_config('app.actor_user_id',:actor,true)"), {"actor": str(admin.user_id)}
    )
    member.status = "inactive"
    db.flush()
    sessions = text("""SELECT active_institution_id FROM auth_sessions
                    WHERE user_id=:user AND revoked_at IS NULL""")
    assert db.scalars(sessions, {"user": member.user_id}).all() == [south]
    db.execute(text("UPDATE users SET status='inactive' WHERE id=:user"), {"user": member.user_id})
    assert not db.scalars(sessions, {"user": member.user_id}).all()


def test_team_provisioning(catalog):
    from secrets import token_urlsafe

    from educentral.core.security import verify_password
    from educentral.db.provision_team import Team, provision

    db, _, _, _ = catalog
    tenant = uuid4()
    team = Team.model_validate(
        {
            "institution_id": tenant,
            "members": [
                {"full_name": f"Integrante {i}", "email": f"{uuid4()}@example.org", "roles": [role]}
                for i, role in enumerate(
                    ["teacher", "admin", "admin", "teacher", "teacher", "teacher"]
                )
            ],
        }
    )
    keys = [token_urlsafe(24) for _ in team.members]
    assert provision(db, team, lambda i: keys[i - 1], create=("Organización", str(tenant))) == 6
    assert provision(db, team, lambda _: pytest.fail("No se debe cambiar ninguna contraseña")) == 0
    counts = db.execute(
        text("""
      SELECT r.system_code,count(*) FROM roles r
      JOIN membership_roles mr ON (mr.institution_id,mr.role_id)=(r.institution_id,r.id)
      WHERE r.institution_id=:tenant GROUP BY r.system_code"""),
        {"tenant": tenant},
    )
    assert dict(counts.all()) == {"admin": 2, "teacher": 4}
    assert db.scalar(text("SELECT count(*) FROM institution_members")) == 6
    assert verify_password(
        db.scalar(select(User.password_hash).where(User.email == team.members[0].email)), keys[0]
    )
    assert db.execute(
        text("""SELECT rp.permission_code,rp.scope FROM role_permissions rp
        JOIN roles r ON (rp.institution_id,rp.role_id)=(r.institution_id,r.id)
        WHERE r.institution_id=:t AND r.system_code='student'"""),
        {"t": tenant},
    ).all() == [("institution.read", "institution")]


def test_shared_mailbox_rejected():
    from pydantic import ValidationError

    from educentral.db.provision_team import Team

    mailbox = uuid4().hex
    with pytest.raises(ValidationError, match="Correos repetidos"):
        Team.model_validate(
            {
                "institution_id": uuid4(),
                "members": [
                    {"full_name": "A", "email": mailbox + "@gmail.com", "roles": ["teacher"]},
                    {"full_name": "B", "email": mailbox + "+alias@gmail.com", "roles": ["admin"]},
                ],
            }
        )
