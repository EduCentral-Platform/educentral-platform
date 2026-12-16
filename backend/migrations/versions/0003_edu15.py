"""EDU-15 Sedes y jornadas"""

import sqlalchemy as sa
from alembic import op

revision = "0003_edu15"
down_revision = "0002_identity_and_auth"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "campuses",
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), server_default=sa.text("'active'"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "address IS NULL OR (char_length(address)<=250 AND address ~ '[^[:space:]]')",
            name=op.f("ck_campuses_address"),
        ),
        sa.CheckConstraint(
            "char_length(name) BETWEEN 1 AND 120 AND name !~ '^[[:space:]]|[[:space:]]$'",
            name=op.f("ck_campuses_name"),
        ),
        sa.CheckConstraint("status IN ('active','inactive')", name=op.f("ck_campuses_status")),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_campuses_institution_id_institutions"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_campuses")),
        sa.UniqueConstraint("institution_id", "id", name="uq_campuses_institution_id_pair"),
    )
    op.create_index(
        "ix_campuses_catalog", "campuses", ["institution_id", "status", "name"], unique=False
    )
    op.create_index(
        "uq_campuses_name",
        "campuses",
        ["institution_id", sa.literal_column("lower(name)")],
        unique=True,
    )
    op.create_table(
        "shifts",
        sa.Column("campus_id", sa.Uuid(), nullable=False),
        sa.Column("start_time", sa.Time(), nullable=False),
        sa.Column("end_time", sa.Time(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), server_default=sa.text("'active'"), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(name) BETWEEN 1 AND 120 AND name !~ '^[[:space:]]|[[:space:]]$'",
            name=op.f("ck_shifts_name"),
        ),
        sa.CheckConstraint(
            "end_time > start_time AND end_time < TIME '24:00'", name=op.f("ck_shifts_interval")
        ),
        sa.CheckConstraint("status IN ('active','inactive')", name=op.f("ck_shifts_status")),
        sa.ForeignKeyConstraint(
            ["institution_id", "campus_id"],
            ["campuses.institution_id", "campuses.id"],
            name="fk_shifts_campus",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_shifts_institution_id_institutions"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_shifts")),
        sa.UniqueConstraint("institution_id", "id", name="uq_shifts_institution_id_pair"),
    )
    op.create_index(
        "ix_shifts_catalog",
        "shifts",
        ["institution_id", "campus_id", "status", "start_time"],
        unique=False,
    )
    op.create_index(
        "uq_shifts_name",
        "shifts",
        ["institution_id", "campus_id", sa.literal_column("lower(name)")],
        unique=True,
    )

    tenant = "institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid"
    for table in ("campuses", "shifts"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} USING ({tenant}) WITH CHECK ({tenant})"
        )

    # El login consulta varias instituciones. La configuración se lee con alcance local.
    op.execute("""
        CREATE VIEW institution_settings WITH (security_barrier=true) AS
        SELECT id, slug, name, legal_name, nit, timezone, primary_color, logo_ref,
               status, version, created_at, updated_at
        FROM institutions
        WHERE id = NULLIF(current_setting('app.institution_id', true), '')::uuid
        WITH LOCAL CHECK OPTION
    """)


def downgrade() -> None:
    op.execute("DROP VIEW institution_settings")
    op.drop_table("shifts")
    op.drop_table("campuses")
