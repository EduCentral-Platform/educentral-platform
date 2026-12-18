"""students"""

import sqlalchemy as sa
from alembic import op

revision = "0004_hu006"
down_revision = "0003_edu15"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_groups",
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.Text(), server_default="active", nullable=False),
        sa.CheckConstraint("btrim(name)<>''", name=op.f("ck_student_groups_name")),
        sa.CheckConstraint(
            "status in ('active','inactive')", name=op.f("ck_student_groups_status")
        ),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_student_groups_institution_id_institutions"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_student_groups")),
        sa.UniqueConstraint("institution_id", "id", name=op.f("uq_student_groups_institution_id")),
    )
    op.create_table(
        "students",
        sa.Column("external_id", sa.Text(), nullable=False),
        sa.Column("birth_date", sa.Date()),
        sa.Column("first_name", sa.Text(), nullable=False),
        sa.Column("last_name", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.Text(), server_default="active", nullable=False),
        sa.CheckConstraint(
            "char_length(external_id) BETWEEN 1 AND 60 AND "
            "external_id !~ '^[[:space:]]|[[:space:]]$'",
            name=op.f("ck_students_external_id"),
        ),
        sa.CheckConstraint(
            "char_length(first_name) BETWEEN 1 AND 160 AND "
            "first_name !~ '^[[:space:]]|[[:space:]]$'",
            name=op.f("ck_students_first_name"),
        ),
        sa.CheckConstraint(
            "char_length(last_name) BETWEEN 1 AND 160 AND last_name !~ '^[[:space:]]|[[:space:]]$'",
            name=op.f("ck_students_last_name"),
        ),
        sa.CheckConstraint(
            "status in ('active','inactive','graduated')", name=op.f("ck_students_status")
        ),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_students_institution_id_institutions"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_students")),
        sa.UniqueConstraint("institution_id", "external_id", name="uq_students_external"),
        sa.UniqueConstraint("institution_id", "id", name=op.f("uq_students_institution_id")),
    )
    op.create_table(
        "enrollments",
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.Text(), server_default="active", nullable=False),
        sa.CheckConstraint(
            "status in ('active','withdrawn','completed')", name=op.f("ck_enrollments_status")
        ),
        sa.UniqueConstraint("institution_id", "id", name="uq_enrollments_identity"),
        sa.CheckConstraint(
            "status='active' OR end_date IS NOT NULL", name=op.f("ck_enrollments_closed")
        ),
        sa.CheckConstraint("end_date>=start_date", name=op.f("ck_enrollments_dates")),
        sa.ForeignKeyConstraint(
            ["institution_id", "group_id"],
            ["student_groups.institution_id", "student_groups.id"],
            name=op.f("fk_enrollments_institution_id_student_groups"),
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "student_id"],
            ["students.institution_id", "students.id"],
            name=op.f("fk_enrollments_institution_id_students"),
        ),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_enrollments_institution_id_institutions"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_enrollments")),
        sa.UniqueConstraint(
            "institution_id", "student_id", "id", name=op.f("uq_enrollments_institution_id")
        ),
    )
    op.create_table(
        "enrollment_history",
        sa.Column("history_id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("institution_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("group_id", sa.Uuid(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["institution_id", "group_id"],
            ["student_groups.institution_id", "student_groups.id"],
            name=op.f("fk_enrollment_history_institution_id_student_groups"),
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "student_id", "id"],
            ["enrollments.institution_id", "enrollments.student_id", "enrollments.id"],
            name=op.f("fk_enrollment_history_institution_id_enrollments"),
        ),
        sa.PrimaryKeyConstraint("history_id", name=op.f("pk_enrollment_history")),
    )
    op.create_index(
        "ix_edu19_timeline",
        "enrollment_history",
        ["institution_id", "student_id", "changed_at", "history_id"],
        unique=False,
    )

    op.execute("""
    CREATE EXTENSION IF NOT EXISTS btree_gist;
    ALTER TABLE enrollments ADD CONSTRAINT ex_enrollments_dates
      EXCLUDE USING gist (institution_id WITH =, student_id WITH =,
        daterange(start_date,end_date,'[]') WITH &&) WHERE (status='active');
    CREATE OR REPLACE FUNCTION archive_student_enrollment() RETURNS trigger
    LANGUAGE plpgsql AS $$
    BEGIN
      INSERT INTO enrollment_history
        (id,institution_id,student_id,group_id,start_date,end_date,status,changed_at)
      VALUES (OLD.id,OLD.institution_id,OLD.student_id,OLD.group_id,
              OLD.start_date,OLD.end_date,OLD.status,clock_timestamp());
      RETURN NEW;
    END $$;

    CREATE FUNCTION edu19_preserve_records() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      RAISE EXCEPTION 'Conserve el historial y use la baja lógica'
        USING ERRCODE = '23514';
    END $$;
    CREATE TRIGGER edu19_protect_history BEFORE UPDATE OR DELETE ON enrollment_history
      FOR EACH ROW EXECUTE FUNCTION edu19_preserve_records();
    CREATE TRIGGER edu19_protect_enrollment BEFORE DELETE ON enrollments
      FOR EACH ROW EXECUTE FUNCTION edu19_preserve_records();
    CREATE TRIGGER edu19_protect_student BEFORE DELETE ON students
      FOR EACH ROW EXECUTE FUNCTION edu19_preserve_records();

    CREATE TRIGGER archive_before_change BEFORE UPDATE ON enrollments
      FOR EACH ROW WHEN (OLD.* IS DISTINCT FROM NEW.*)
      EXECUTE FUNCTION archive_student_enrollment();
    INSERT INTO permissions(code,description,delegable)
      VALUES ('students.manage','Gestionar estudiantes',false),
             ('students.read','Consultar estudiantes',false),
             ('enrollments.manage','Gestionar matrículas',false),
             ('enrollments.read','Consultar matrículas',false) ON CONFLICT (code) DO NOTHING;
    INSERT INTO role_permissions(institution_id,role_id,permission_code,scope)
      SELECT institution_id,id,code,'institution' FROM roles CROSS JOIN permissions
      WHERE system_code='admin' AND code IN
        ('students.read','students.manage','enrollments.read','enrollments.manage')
      ON CONFLICT DO NOTHING;
    """)
    for table in ("student_groups", "students", "enrollments", "enrollment_history"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} USING "
            "(institution_id=nullif(current_setting('app.institution_id',true),'')::uuid)"
        )


def downgrade() -> None:
    op.drop_index("ix_edu19_timeline", table_name="enrollment_history")
    op.drop_table("enrollment_history")
    op.drop_table("enrollments")
    op.drop_table("students")
    op.drop_table("student_groups")
    op.execute("""
    DROP FUNCTION archive_student_enrollment();
    DROP FUNCTION edu19_preserve_records();
    DELETE FROM role_permissions WHERE permission_code IN
      ('students.read','students.manage','enrollments.read','enrollments.manage');
    DELETE FROM permissions WHERE code IN
      ('students.read','students.manage','enrollments.read','enrollments.manage');
    """)
