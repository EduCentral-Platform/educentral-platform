"""Entidades ORM de identidad, membresías, RBAC y sesiones (EDU-10 / HU-001)."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    LargeBinary,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import CITEXT
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from educentral.models.base import Base


class Institution(Base):
    """Institución educativa (tenant)."""

    __tablename__ = "institutions"
    __table_args__ = (
        CheckConstraint("primary_color ~ '^#[0-9A-Fa-f]{6}$'", name="primary_color_hex"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        CheckConstraint("version > 0", name="version_positive"),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    legal_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    nit: Mapped[str | None] = mapped_column(Text, nullable=True, unique=True)
    timezone: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="America/Bogota",
        server_default=text("'America/Bogota'"),
    )
    primary_color: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_ref: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )
    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class User(Base):
    """Identidad global de usuario."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("status IN ('active','inactive','locked')", name="status"),
        CheckConstraint(
            "char_length(email::text) BETWEEN 3 AND 254 AND email::text !~ '[[:space:]]'",
            name="email_format",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    email: Mapped[str] = mapped_column(CITEXT(), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class Permission(Base):
    """Catálogo global de permisos."""

    __tablename__ = "permissions"

    code: Mapped[str] = mapped_column(Text, primary_key=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    delegable: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )


class Membership(Base):
    """Membresía de un usuario dentro de una institución."""

    __tablename__ = "memberships"
    __table_args__ = (
        CheckConstraint("status IN ('active','inactive')", name="status"),
        UniqueConstraint("institution_id", "user_id", name="uq_memberships_institution_user"),
        Index("memberships_user_idx", "user_id", "institution_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("institutions.id"),
        primary_key=True,
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class Role(Base):
    """Rol institucional (sistema o personalizado)."""

    __tablename__ = "roles"
    __table_args__ = (
        CheckConstraint("is_system = (system_code IS NOT NULL)", name="system_code_match"),
        CheckConstraint("status IN ('active','inactive')", name="status"),
        UniqueConstraint("institution_id", "name", name="uq_roles_institution_name"),
        UniqueConstraint("institution_id", "system_code", name="uq_roles_institution_system_code"),
    )

    institution_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("institutions.id"),
        primary_key=True,
    )
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(CITEXT(), nullable=False)
    is_system: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    system_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="active",
        server_default=text("'active'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class RolePermission(Base):
    """Permiso concedido a un rol con alcance explícito."""

    __tablename__ = "role_permissions"
    __table_args__ = (
        CheckConstraint("scope IN ('institution','assignment','group','own')", name="scope"),
        ForeignKeyConstraint(
            ["institution_id", "role_id"],
            ["roles.institution_id", "roles.id"],
            name="fk_role_permissions_role",
        ),
        Index("role_permissions_code_idx", "permission_code"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    role_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    permission_code: Mapped[str] = mapped_column(
        Text,
        ForeignKey("permissions.code"),
        primary_key=True,
    )
    scope: Mapped[str] = mapped_column(Text, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class MembershipRole(Base):
    """Asignación de roles a una membresía."""

    __tablename__ = "membership_roles"
    __table_args__ = (
        ForeignKeyConstraint(
            ["institution_id", "membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_membership_roles_membership",
        ),
        ForeignKeyConstraint(
            ["institution_id", "role_id"],
            ["roles.institution_id", "roles.id"],
            name="fk_membership_roles_role",
        ),
        Index("membership_roles_role_idx", "institution_id", "role_id"),
    )

    institution_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    membership_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    role_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class AuthSession(Base):
    """Sesión opaca almacenada en servidor mediante hashes SHA-256 de 32 bytes."""

    __tablename__ = "auth_sessions"
    __table_args__ = (
        CheckConstraint("octet_length(token_hash) = 32", name="token_hash_len"),
        CheckConstraint("octet_length(csrf_hash) = 32", name="csrf_hash_len"),
        CheckConstraint("expires_at > created_at", name="expires_after_created"),
        CheckConstraint("revoked_at >= created_at", name="revoked_after_created"),
        ForeignKeyConstraint(
            ["active_institution_id", "user_id"],
            ["memberships.institution_id", "memberships.user_id"],
            name="fk_auth_sessions_active_membership",
        ),
        Index(
            "auth_sessions_live_user_idx",
            "user_id",
            postgresql_where=text("revoked_at IS NULL"),
        ),
        Index("auth_sessions_expiry_idx", "expires_at"),
    )

    token_hash: Mapped[bytes] = mapped_column(LargeBinary, primary_key=True)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    active_institution_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        nullable=True,
    )
    csrf_hash: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
