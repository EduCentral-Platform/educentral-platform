"""Identidad, membresías, RBAC base y sesiones opacas (HU-001 / EDU-14)."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002_identity_and_auth"
down_revision = "0001_base"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS citext")
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "institutions",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("slug", sa.Text(), nullable=False, unique=True),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("legal_name", sa.Text(), nullable=True),
        sa.Column("nit", sa.Text(), nullable=True, unique=True),
        sa.Column(
            "timezone",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'America/Bogota'"),
        ),
        sa.Column("primary_color", sa.Text(), nullable=True),
        sa.Column("logo_ref", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'active'"),
        ),
        sa.Column(
            "version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("1"),
        ),
        sa.CheckConstraint(
            "primary_color ~ '^#[0-9A-Fa-f]{6}$'",
            name="ck_institutions_primary_color_hex",
        ),
        sa.CheckConstraint("status IN ('active','inactive')", name="ck_institutions_status"),
        sa.CheckConstraint("version > 0", name="ck_institutions_version_positive"),
    )

    op.create_table(
        "users",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("email", postgresql.CITEXT(), nullable=False, unique=True),
        sa.Column("full_name", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column(
            "status",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'active'"),
        ),
        sa.CheckConstraint(
            "status IN ('active','inactive','locked')",
            name="ck_users_status",
        ),
    )

    op.create_table(
        "permissions",
        sa.Column("code", sa.Text(), primary_key=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column(
            "delegable",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
    )

    op.create_table(
        "memberships",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "institution_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("institutions.id"),
            nullable=False,
        ),
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'active'"),
        ),
        sa.PrimaryKeyConstraint("institution_id", "id", name="pk_memberships"),
        sa.UniqueConstraint("institution_id", "user_id", name="uq_memberships_institution_user"),
        sa.CheckConstraint("status IN ('active','inactive')", name="ck_memberships_status"),
    )
    op.create_index("memberships_user_idx", "memberships", ["user_id", "institution_id"])

    op.create_table(
        "roles",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "institution_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("institutions.id"),
            nullable=False,
        ),
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("name", postgresql.CITEXT(), nullable=False),
        sa.Column(
            "is_system",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column("system_code", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Text(),
            nullable=False,
            server_default=sa.text("'active'"),
        ),
        sa.PrimaryKeyConstraint("institution_id", "id", name="pk_roles"),
        sa.UniqueConstraint("institution_id", "name", name="uq_roles_institution_name"),
        sa.UniqueConstraint(
            "institution_id",
            "system_code",
            name="uq_roles_institution_system_code",
        ),
        sa.CheckConstraint(
            "is_system = (system_code IS NOT NULL)",
            name="ck_roles_system_code_match",
        ),
        sa.CheckConstraint("status IN ('active','inactive')", name="ck_roles_status"),
    )

    op.create_table(
        "role_permissions",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("institution_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "permission_code",
            sa.Text(),
            sa.ForeignKey("permissions.code"),
            nullable=False,
        ),
        sa.Column("scope", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint(
            "institution_id",
            "role_id",
            "permission_code",
            "scope",
            name="pk_role_permissions",
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "role_id"],
            ["roles.institution_id", "roles.id"],
            name="fk_role_permissions_role",
        ),
        sa.CheckConstraint(
            "scope IN ('institution','assignment','group','own')",
            name="ck_role_permissions_scope",
        ),
    )
    op.create_index("role_permissions_code_idx", "role_permissions", ["permission_code"])

    op.create_table(
        "membership_roles",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("institution_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("membership_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.PrimaryKeyConstraint(
            "institution_id",
            "membership_id",
            "role_id",
            name="pk_membership_roles",
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_membership_roles_membership",
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "role_id"],
            ["roles.institution_id", "roles.id"],
            name="fk_membership_roles_role",
        ),
    )
    op.create_index(
        "membership_roles_role_idx",
        "membership_roles",
        ["institution_id", "role_id"],
    )

    op.create_table(
        "auth_sessions",
        sa.Column("token_hash", sa.LargeBinary(), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column("active_institution_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("csrf_hash", sa.LargeBinary(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["active_institution_id", "user_id"],
            ["memberships.institution_id", "memberships.user_id"],
            name="fk_auth_sessions_active_membership",
        ),
        sa.CheckConstraint("octet_length(token_hash) = 32", name="ck_auth_sessions_token_hash_len"),
        sa.CheckConstraint("octet_length(csrf_hash) = 32", name="ck_auth_sessions_csrf_hash_len"),
        sa.CheckConstraint(
            "expires_at > created_at",
            name="ck_auth_sessions_expires_after_created",
        ),
        sa.CheckConstraint(
            "revoked_at >= created_at",
            name="ck_auth_sessions_revoked_after_created",
        ),
    )
    op.create_index(
        "auth_sessions_live_user_idx",
        "auth_sessions",
        ["user_id"],
        postgresql_where=sa.text("revoked_at IS NULL"),
    )
    op.create_index("auth_sessions_expiry_idx", "auth_sessions", ["expires_at"])

    # RLS habilitado en tablas tenant-scoped como defensa en profundidad (ADR-002).
    tenant_expr = "institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid"
    for table in ("roles", "role_permissions", "membership_roles"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} "
            f"USING ({tenant_expr}) WITH CHECK ({tenant_expr})"
        )


def downgrade() -> None:
    for table in ("membership_roles", "role_permissions", "roles"):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    op.drop_index("auth_sessions_expiry_idx", table_name="auth_sessions")
    op.drop_index("auth_sessions_live_user_idx", table_name="auth_sessions")
    op.drop_table("auth_sessions")
    op.drop_index("membership_roles_role_idx", table_name="membership_roles")
    op.drop_table("membership_roles")
    op.drop_index("role_permissions_code_idx", table_name="role_permissions")
    op.drop_table("role_permissions")
    op.drop_table("roles")
    op.drop_index("memberships_user_idx", table_name="memberships")
    op.drop_table("memberships")
    op.drop_table("permissions")
    op.drop_table("users")
    op.drop_table("institutions")
