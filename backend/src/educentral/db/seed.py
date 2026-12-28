"""Seed sintético e idempotente para pruebas locales y demo (HU-001 / EDU-14)."""

from dataclasses import dataclass
from os import getenv
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from educentral.core.security import hash_password
from educentral.database import SessionLocal, set_tenant_context
from educentral.db.seed_organization import seed_organization
from educentral.models import (
    Institution,
    Membership,
    MembershipRole,
    Permission,
    Role,
    RolePermission,
    User,
)

# Identificadores sintéticos deterministas para entornos de desarrollo y QA.
INSTITUTION_NORTE_ID = UUID("11111111-1111-4111-8111-111111111111")
INSTITUTION_SUR_ID = UUID("22222222-2222-4222-8222-222222222222")

BASE_PERMISSIONS: tuple[tuple[str, str, bool], ...] = (
    ("institution.read", "Consultar datos de la institución activa", True),
    ("institution.manage", "Administrar datos y marca institucional", False),
    ("roles.manage", "Gestionar roles y permisos delegables", False),
    ("students.manage", "Gestionar estudiantes", False),
    ("students.read", "Consultar estudiantes", False),
    ("enrollments.manage", "Gestionar matrículas", False),
    ("enrollments.read", "Consultar matrículas", False),
    ("users.manage", "Gestionar usuarios y membresías", False),
    ("attendance.read", "Consultar registros de asistencia", True),
    ("attendance.write", "Registrar asistencia de clase", True),
    ("catalog.read", "Consultar catálogos académicos", True),
    ("catalog.manage", "Administrar catálogos académicos", False),
    ("period.manage", "Administrar periodos académicos", False),
)


@dataclass(frozen=True)
class SeedAccount:
    """Definición de cuenta sintética para pruebas locales."""

    email: str
    full_name: str
    status: str
    memberships: tuple[tuple[UUID, str, str], ...]  # (institution_id, membership_status, role_code)


DEMO_ACCOUNTS: tuple[SeedAccount, ...] = (
    SeedAccount(
        email="admin.norte@demo.educentral.edu.co",
        full_name="Laura Demo Administradora",
        status="active",
        memberships=((INSTITUTION_NORTE_ID, "active", "admin"),),
    ),
    SeedAccount(
        email="docente.multi@demo.educentral.edu.co",
        full_name="Carlos Demo Multiinstitución",
        status="active",
        memberships=(
            (INSTITUTION_NORTE_ID, "active", "teacher"),
            (INSTITUTION_SUR_ID, "active", "teacher"),
        ),
    ),
    SeedAccount(
        email="inactivo@demo.educentral.edu.co",
        full_name="Sofía Demo Inactiva",
        status="inactive",
        memberships=((INSTITUTION_NORTE_ID, "active", "teacher"),),
    ),
    SeedAccount(
        email="bloqueado@demo.educentral.edu.co",
        full_name="Mateo Demo Bloqueado",
        status="locked",
        memberships=((INSTITUTION_NORTE_ID, "active", "teacher"),),
    ),
)


def _upsert_institution(
    db: Session,
    *,
    institution_id: UUID,
    slug: str,
    name: str,
    primary_color: str,
) -> Institution:
    institution = db.get(Institution, institution_id)
    if institution is None:
        institution = Institution(
            id=institution_id,
            slug=slug,
            name=name,
            timezone="America/Bogota",
            primary_color=primary_color,
            status="active",
        )
        db.add(institution)
        db.flush()
    return institution


def _upsert_role(
    db: Session,
    *,
    institution_id: UUID,
    name: str,
    system_code: str,
    grants: tuple[tuple[str, str], ...],
) -> Role:
    set_tenant_context(db, institution_id)
    role = db.scalar(
        select(Role).where(
            Role.institution_id == institution_id,
            Role.system_code == system_code,
        )
    )
    if role is None:
        role = Role(
            institution_id=institution_id,
            name=name,
            is_system=True,
            system_code=system_code,
            status="active",
        )
        db.add(role)
        db.flush()

    for permission_code, scope in grants:
        existing = db.get(RolePermission, (institution_id, role.id, permission_code, scope))
        if existing is None:
            db.add(
                RolePermission(
                    institution_id=institution_id,
                    role_id=role.id,
                    permission_code=permission_code,
                    scope=scope,
                )
            )
    db.flush()
    return role


def seed_identity_demo(db: Session, *, demo_password: str | None = None) -> None:
    """Inserta instituciones, permisos, roles y usuarios sintéticos de forma idempotente."""

    password = demo_password or getenv("SEED_DEMO_PASSWORD") or "EduCentral.Demo2026!"
    password_hash = hash_password(password)

    for code, description, delegable in BASE_PERMISSIONS:
        if db.get(Permission, code) is None:
            db.add(Permission(code=code, description=description, delegable=delegable))
    db.flush()

    _upsert_institution(
        db,
        institution_id=INSTITUTION_NORTE_ID,
        slug="colegio-demo-norte",
        name="Colegio Demo Norte",
        primary_color="#0F4C81",
    )
    _upsert_institution(
        db,
        institution_id=INSTITUTION_SUR_ID,
        slug="colegio-demo-sur",
        name="Colegio Demo Sur",
        primary_color="#1B6B5A",
    )

    db.flush()
    for tenant in (INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID):
        seed_organization(db, tenant)

    admin_grants = tuple((code, "institution") for code, _, _ in BASE_PERMISSIONS)
    teacher_grants = (
        ("institution.read", "institution"),
        ("attendance.read", "assignment"),
        ("attendance.write", "assignment"),
    )

    roles_by_key: dict[tuple[UUID, str], Role] = {}
    for inst_id in (INSTITUTION_NORTE_ID, INSTITUTION_SUR_ID):
        roles_by_key[(inst_id, "admin")] = _upsert_role(
            db,
            institution_id=inst_id,
            name="Administrador",
            system_code="admin",
            grants=admin_grants,
        )
        roles_by_key[(inst_id, "teacher")] = _upsert_role(
            db,
            institution_id=inst_id,
            name="Docente",
            system_code="teacher",
            grants=teacher_grants,
        )

    for account in DEMO_ACCOUNTS:
        user = db.scalar(select(User).where(User.email == account.email))
        if user is None:
            user = User(
                email=account.email,
                full_name=account.full_name,
                password_hash=password_hash,
                status=account.status,
            )
            db.add(user)
            db.flush()

        for inst_id, membership_status, role_code in account.memberships:
            set_tenant_context(db, inst_id)
            membership = db.scalar(
                select(Membership).where(
                    Membership.institution_id == inst_id,
                    Membership.user_id == user.id,
                )
            )
            if membership is None:
                membership = Membership(
                    institution_id=inst_id,
                    user_id=user.id,
                    status=membership_status,
                )
                db.add(membership)
                db.flush()

            role = roles_by_key[(inst_id, role_code)]
            if db.get(MembershipRole, (inst_id, membership.id, role.id)) is None:
                db.add(
                    MembershipRole(
                        institution_id=inst_id,
                        membership_id=membership.id,
                        role_id=role.id,
                    )
                )

    db.commit()


def main() -> None:
    """Punto de entrada CLI: `uv run python -m educentral.db.seed`."""

    with SessionLocal() as db:
        seed_identity_demo(db)


if __name__ == "__main__":
    main()
