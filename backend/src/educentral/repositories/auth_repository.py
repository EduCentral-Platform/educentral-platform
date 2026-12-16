"""Repositorio de identidad, membresías, permisos efectivos y sesiones opacas."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from educentral.database import set_tenant_context
from educentral.domain.auth import EffectiveGrant, InstitutionSummary
from educentral.models import (
    AuthSession,
    Institution,
    Membership,
    MembershipRole,
    Role,
    RolePermission,
    User,
)


class AuthRepository:
    """Encapsula todas las consultas SQLAlchemy del módulo de autenticación."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_user_by_email(self, email: str) -> User | None:
        """Busca un usuario por correo (case-insensitive vía CITEXT)."""

        stmt = select(User).where(User.email == email.strip())
        return self._db.scalar(stmt)

    def get_user_by_id(self, user_id: UUID) -> User | None:
        """Obtiene un usuario por su identificador."""

        return self._db.get(User, user_id)

    def update_password_hash(self, user: User, new_hash: str) -> None:
        """Actualiza el hash de contraseña tras un rehash Argon2id."""

        user.password_hash = new_hash
        self._db.add(user)

    def list_active_institutions_for_user(self, user_id: UUID) -> tuple[InstitutionSummary, ...]:
        """Lista instituciones activas donde el usuario tiene membresía activa."""

        stmt = (
            select(Institution.id, Institution.name)
            .join(Membership, Membership.institution_id == Institution.id)
            .where(
                Membership.user_id == user_id,
                Membership.status == "active",
                Institution.status == "active",
            )
            .order_by(Institution.name.asc(), Institution.id.asc())
        )
        rows = self._db.execute(stmt).all()
        return tuple(InstitutionSummary(id=row.id, name=row.name) for row in rows)

    def get_active_membership(self, *, user_id: UUID, institution_id: UUID) -> Membership | None:
        """Verifica si existe membresía activa en una institución activa."""

        stmt = (
            select(Membership)
            .join(Institution, Institution.id == Membership.institution_id)
            .where(
                Membership.user_id == user_id,
                Membership.institution_id == institution_id,
                Membership.status == "active",
                Institution.status == "active",
            )
        )
        return self._db.scalar(stmt)

    def list_effective_grants(
        self,
        *,
        user_id: UUID,
        institution_id: UUID,
    ) -> tuple[EffectiveGrant, ...]:
        """Obtiene los permisos efectivos (código + alcance) para una membresía activa."""

        set_tenant_context(self._db, institution_id)
        stmt = (
            select(RolePermission.permission_code, RolePermission.scope)
            .distinct()
            .join(
                Role,
                (Role.institution_id == RolePermission.institution_id)
                & (Role.id == RolePermission.role_id),
            )
            .join(
                MembershipRole,
                (MembershipRole.institution_id == Role.institution_id)
                & (MembershipRole.role_id == Role.id),
            )
            .join(
                Membership,
                (Membership.institution_id == MembershipRole.institution_id)
                & (Membership.id == MembershipRole.membership_id),
            )
            .where(
                Membership.institution_id == institution_id,
                Membership.user_id == user_id,
                Membership.status == "active",
                Role.status == "active",
            )
            .order_by(RolePermission.permission_code.asc(), RolePermission.scope.asc())
        )
        rows = self._db.execute(stmt).all()
        return tuple(
            EffectiveGrant(permission_code=row.permission_code, scope=row.scope) for row in rows
        )

    def create_session(
        self,
        *,
        token_hash: bytes,
        user_id: UUID,
        active_institution_id: UUID | None,
        csrf_hash: bytes,
        created_at: datetime,
        expires_at: datetime,
    ) -> AuthSession:
        """Persiste una nueva sesión opaca en servidor."""

        session_row = AuthSession(
            token_hash=token_hash,
            user_id=user_id,
            active_institution_id=active_institution_id,
            csrf_hash=csrf_hash,
            created_at=created_at,
            expires_at=expires_at,
        )
        self._db.add(session_row)
        self._db.flush()
        return session_row

    def get_session_by_token_hash(self, token_hash: bytes) -> AuthSession | None:
        """Busca una sesión por el digest SHA-256 de 32 bytes del token opaco."""

        return self._db.get(AuthSession, token_hash)

    def revoke_session(self, session_row: AuthSession, *, revoked_at: datetime) -> None:
        """Marca una sesión como revocada."""

        session_row.revoked_at = revoked_at
        self._db.add(session_row)
        self._db.flush()
