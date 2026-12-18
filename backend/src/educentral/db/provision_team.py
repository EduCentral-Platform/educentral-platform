"""Alta privada, transaccional e idempotente de usuarios y membresías."""

import sys
from argparse import ArgumentParser
from collections.abc import Callable
from getpass import getpass
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    ValidationError,
    model_validator,
)
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from educentral.core.security import hash_password
from educentral.database import SessionLocal, set_tenant_context
from educentral.db.seed import BASE_PERMISSIONS
from educentral.models import (
    Institution,
    Membership,
    MembershipRole,
    Permission,
    Role,
    RolePermission,
    User,
)

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]


ROLE_NAMES = {"admin": "Administrador", "teacher": "Docente", "student": "Alumno"}
GRANTS = {
    "admin": {code: "institution" for code, _, _ in BASE_PERMISSIONS},
    "teacher": {
        "institution.read": "institution",
        "attendance.read": "assignment",
        "attendance.write": "assignment",
    },
    "student": {"institution.read": "institution"},
}


class MemberInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: Name
    email: EmailStr = Field(max_length=254)
    roles: list[Literal["admin", "teacher", "student"]] = Field(min_length=1, max_length=100)


class NewInstitution(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name
    slug: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=120)


def mailbox(email: str) -> str:
    local, domain = email.casefold().rsplit("@", 1)
    if domain == "gmail.com":
        local = local.split("+", 1)[0].replace(".", "")
    return local + "@" + domain


class Team(BaseModel):
    model_config = ConfigDict(extra="forbid")
    institution_id: UUID
    new_institution: NewInstitution | None = None
    members: list[MemberInput] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_team(self):
        emails = [mailbox(m.email) for m in self.members]
        if len(emails) != len(set(emails)):
            raise ValueError("Correos repetidos")
        for member in self.members:
            if len(set(member.roles)) != len(member.roles):
                raise ValueError("Rol repetido")
        return self


def provision(
    db: Session,
    team: Team,
    credential: Callable[[int], str],
    *,
    create: tuple[str, str] | None = None,
) -> int:
    """El llamador confirma o revierte la transacción. No reemplaza accesos existentes."""
    tid = team.institution_id
    tenant = db.get(Institution, tid, with_for_update=True)
    if tenant is None:
        if not create or not all(v.strip() for v in create):
            raise ValueError("Institución inexistente. Verifica el UUID.")
        if not any("admin" in m.roles for m in team.members):
            raise ValueError("Falta el primer administrador.")
        db.add(Institution(id=tid, name=create[0].strip(), slug=create[1].strip()))
        db.flush()
    elif tenant.status != "active" or (create and create != (tenant.name, tenant.slug)):
        raise ValueError("No se puede crear de nuevo ni usar una institución inactiva.")
    set_tenant_context(db, tid)
    roles = {}
    for label in ROLE_NAMES:
        role = db.scalar(
            select(Role)
            .where(Role.institution_id == tid, Role.system_code == label)
            .with_for_update()
        )
        if role is None:
            role = Role(
                institution_id=tid, name=ROLE_NAMES[label], system_code=label, is_system=True
            )
            db.add(role)
            db.flush()
            for code, description, delegable in BASE_PERMISSIONS:
                if code not in GRANTS[label]:
                    continue
                permission = db.get(Permission, code)
                if permission is None:
                    db.add(Permission(code=code, description=description, delegable=delegable))
                    db.flush()
                elif label != "admin" and not permission.delegable:
                    raise ValueError("Permiso no delegable.")
                db.add(
                    RolePermission(
                        institution_id=tid,
                        role_id=role.id,
                        permission_code=code,
                        scope=GRANTS[label][code],
                    )
                )
            db.flush()
        else:
            current = set(
                db.execute(
                    select(RolePermission.permission_code, RolePermission.scope).where(
                        RolePermission.institution_id == tid, RolePermission.role_id == role.id
                    )
                ).all()
            )
            if role.status != "active" or current != set(GRANTS[label].items()):
                raise ValueError("Estado o permisos incompatibles con el catálogo institucional.")
        roles[label] = role.id

    created = 0
    for index, member in enumerate(team.members, 1):
        user = db.scalar(select(User).where(User.email == member.email).with_for_update())
        if user is None:
            user = User(
                full_name=member.full_name,
                email=member.email,
                password_hash=hash_password(credential(index)),
            )
            db.add(user)
            db.flush()
            membership = Membership(institution_id=tid, user_id=user.id)
            db.add(membership)
            db.flush()
            created += 1
        else:
            membership = db.scalar(
                select(Membership)
                .where(Membership.institution_id == tid, Membership.user_id == user.id)
                .with_for_update()
            )
            if (
                not membership
                or user.full_name != member.full_name
                or user.status != "active"
                or membership.status != "active"
            ):
                raise ValueError(
                    f"Fila {index}: verifica identidad y vinculación antes de continuar."
                )
        for label in member.roles:
            rid = roles[label]
            if not db.get(MembershipRole, (tid, membership.id, rid)):
                db.add(MembershipRole(institution_id=tid, membership_id=membership.id, role_id=rid))
                db.flush()
    return created


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        if not args.file.is_file():
            raise ValueError("Falta la ficha privada.")
        team = Team.model_validate_json(args.file.read_bytes())
        if not args.apply:
            print(f"Ficha válida: {len(team.members)} integrantes. Sin cambios en la base.")
            return
        if not sys.stdin.isatty():
            raise ValueError("Utiliza una terminal interactiva.")

        def password(index: int) -> str:
            value = getpass(f"Contraseña personal de la fila {index}: ")
            if not 12 <= len(value) <= 256 or value != getpass("Confirmar contraseña: "):
                raise ValueError("Contraseña inválida o confirmación distinta.")
            return value

        with SessionLocal.begin() as db:
            count = provision(
                db,
                team,
                password,
                create=(team.new_institution.name, team.new_institution.slug)
                if team.new_institution
                else None,
            )
        print(f"Alta confirmada. Cuentas nuevas: {count}.")
    except ValidationError as exc:
        fields = [
            ".".join(map(str, e["loc"])) or "roles/correos" for e in exc.errors(include_input=False)
        ]
        raise SystemExit("Revisa los campos: " + ", ".join(fields)) from None
    except (OSError, SQLAlchemyError):
        raise SystemExit(
            "Error de lectura o base de datos. Verifica las restricciones y la conexión."
        ) from None
    except ValueError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
