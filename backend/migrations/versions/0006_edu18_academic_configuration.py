"""HU-005 / EDU-18: catálogos académicos, periodos y migración de grupos provisionales."""

from alembic import op

revision = "0006_edu18"
down_revision = "0005_merge_edu17_hu006"
branch_labels = None
depends_on = None

_TENANT = "institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid"
_ACADEMIC_TABLES = (
    "academic_years",
    "academic_periods",
    "grade_levels",
    "groups",
    "subjects",
)


def _enable_rls(table: str) -> None:
    op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY tenant_isolation ON {table} USING ({_TENANT}) WITH CHECK ({_TENANT})"
    )


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE academic_years (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            year smallint NOT NULL CONSTRAINT ck_academic_years_year_range
                CHECK (year BETWEEN 1900 AND 9999),
            start_date date NOT NULL,
            end_date date NOT NULL CONSTRAINT ck_academic_years_date_order
                CHECK (end_date >= start_date),
            status text NOT NULL DEFAULT 'active' CONSTRAINT ck_academic_years_status
                CHECK (status IN ('active','inactive')),
            CONSTRAINT pk_academic_years PRIMARY KEY (institution_id, id),
            CONSTRAINT fk_academic_years_institution_id_institutions
                FOREIGN KEY (institution_id) REFERENCES institutions(id),
            CONSTRAINT uq_academic_years_institution_year UNIQUE (institution_id, year),
            CONSTRAINT ex_academic_years_overlap EXCLUDE USING gist (
                institution_id WITH =,
                daterange(start_date, end_date, '[]') WITH &&
            )
        )
        """
    )
    op.execute(
        """
        CREATE TABLE academic_periods (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            academic_year_id uuid NOT NULL,
            name text NOT NULL,
            start_date date NOT NULL,
            end_date date NOT NULL CONSTRAINT ck_academic_periods_date_order
                CHECK (end_date >= start_date),
            weight_percent numeric NOT NULL CONSTRAINT ck_academic_periods_weight_percent
                CHECK (weight_percent BETWEEN 0 AND 100 AND scale(weight_percent) <= 2),
            status text NOT NULL DEFAULT 'planned' CONSTRAINT ck_academic_periods_status
                CHECK (status IN ('planned','open','closed','inactive')),
            version integer NOT NULL DEFAULT 1 CONSTRAINT ck_academic_periods_version_positive
                CHECK (version > 0),
            CONSTRAINT pk_academic_periods PRIMARY KEY (institution_id, id),
            CONSTRAINT uq_academic_periods_year_name
                UNIQUE (institution_id, academic_year_id, name),
            CONSTRAINT fk_academic_periods_year FOREIGN KEY (institution_id, academic_year_id)
                REFERENCES academic_years(institution_id, id),
            CONSTRAINT ex_academic_periods_overlap EXCLUDE USING gist (
                institution_id WITH =,
                academic_year_id WITH =,
                daterange(start_date, end_date, '[]') WITH &&
            ) WHERE (status <> 'inactive')
        )
        """
    )
    op.execute(
        """
        CREATE TABLE grade_levels (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            name text NOT NULL,
            order_index smallint NOT NULL CONSTRAINT ck_grade_levels_order_index_nonneg
                CHECK (order_index >= 0),
            status text NOT NULL DEFAULT 'active' CONSTRAINT ck_grade_levels_status
                CHECK (status IN ('active','inactive')),
            CONSTRAINT pk_grade_levels PRIMARY KEY (institution_id, id),
            CONSTRAINT fk_grade_levels_institution_id_institutions
                FOREIGN KEY (institution_id) REFERENCES institutions(id),
            CONSTRAINT uq_grade_levels_institution_name UNIQUE (institution_id, name)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE groups (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            academic_year_id uuid NOT NULL,
            shift_id uuid NOT NULL,
            grade_level_id uuid NOT NULL,
            name text NOT NULL,
            status text NOT NULL DEFAULT 'active' CONSTRAINT ck_groups_status
                CHECK (status IN ('active','inactive')),
            CONSTRAINT pk_groups PRIMARY KEY (institution_id, id),
            CONSTRAINT uq_groups_year_shift_name
                UNIQUE (institution_id, academic_year_id, shift_id, name),
            CONSTRAINT fk_groups_year FOREIGN KEY (institution_id, academic_year_id)
                REFERENCES academic_years(institution_id, id),
            CONSTRAINT fk_groups_shift FOREIGN KEY (institution_id, shift_id)
                REFERENCES shifts(institution_id, id),
            CONSTRAINT fk_groups_grade_level FOREIGN KEY (institution_id, grade_level_id)
                REFERENCES grade_levels(institution_id, id)
        )
        """
    )
    op.execute("CREATE INDEX groups_shift_idx ON groups(institution_id, shift_id)")
    op.execute("CREATE INDEX groups_grade_level_idx ON groups(institution_id, grade_level_id)")
    op.execute(
        """
        CREATE TABLE subjects (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            code text NOT NULL,
            name text NOT NULL,
            status text NOT NULL DEFAULT 'active' CONSTRAINT ck_subjects_status
                CHECK (status IN ('active','inactive')),
            CONSTRAINT pk_subjects PRIMARY KEY (institution_id, id),
            CONSTRAINT fk_subjects_institution_id_institutions
                FOREIGN KEY (institution_id) REFERENCES institutions(id),
            CONSTRAINT uq_subjects_institution_code UNIQUE (institution_id, code)
        )
        """
    )

    # El catálogo provisional de HU-006 tiene RLS forzado. El propietario de la migración
    # necesita leer todos los tenants para trasladar los grupos sin perder ninguno.
    op.execute("ALTER TABLE student_groups DISABLE ROW LEVEL SECURITY")

    # Cada institución con grupos provisionales recibe un año, grado, sede y jornada
    # "legado" deterministas. Así los grupos históricos conservan su UUID y su estado sin
    # inventar datos académicos reales ni mezclarlos con la configuración vigente.
    op.execute(
        """
        INSERT INTO academic_years
            (created_at, updated_at, institution_id, id, year, start_date, end_date, status)
        SELECT now(), now(), tenants.institution_id,
               (md5('edu18:legacy-year:' || tenants.institution_id::text))::uuid,
               1900, DATE '1900-01-01', DATE '1900-12-31', 'active'
        FROM (SELECT DISTINCT institution_id FROM student_groups) AS tenants
        """
    )
    op.execute(
        """
        INSERT INTO campuses
            (id, institution_id, name, status, created_at, updated_at)
        SELECT (md5('edu18:legacy-campus:' || tenants.institution_id::text))::uuid,
               tenants.institution_id,
               'Sede legado ' || tenants.institution_id::text,
               'active', now(), now()
        FROM (SELECT DISTINCT institution_id FROM student_groups) AS tenants
        """
    )
    op.execute(
        """
        INSERT INTO shifts
            (id, institution_id, campus_id, name, start_time, end_time, status,
             created_at, updated_at)
        SELECT (md5('edu18:legacy-shift:' || tenants.institution_id::text))::uuid,
               tenants.institution_id,
               (md5('edu18:legacy-campus:' || tenants.institution_id::text))::uuid,
               'Jornada legado ' || tenants.institution_id::text,
               TIME '00:00', TIME '23:59', 'active', now(), now()
        FROM (SELECT DISTINCT institution_id FROM student_groups) AS tenants
        """
    )
    op.execute(
        """
        INSERT INTO grade_levels
            (created_at, updated_at, institution_id, id, name, order_index, status)
        SELECT now(), now(), tenants.institution_id,
               (md5('edu18:legacy-grade:' || tenants.institution_id::text))::uuid,
               'Grado legado', 0, 'active'
        FROM (SELECT DISTINCT institution_id FROM student_groups) AS tenants
        """
    )
    op.execute(
        """
        DO $$
        DECLARE
            item RECORD;
            legacy_year uuid;
            legacy_grade uuid;
            legacy_shift uuid;
            candidate text;
            suffix integer;
        BEGIN
            FOR item IN
                SELECT institution_id, id, name, status
                FROM student_groups
                ORDER BY institution_id, id
            LOOP
                legacy_year := md5('edu18:legacy-year:' || item.institution_id::text)::uuid;
                legacy_grade := md5('edu18:legacy-grade:' || item.institution_id::text)::uuid;
                legacy_shift := md5('edu18:legacy-shift:' || item.institution_id::text)::uuid;
                candidate := item.name;
                suffix := 2;
                WHILE EXISTS (
                    SELECT 1 FROM groups g
                    WHERE g.institution_id = item.institution_id
                      AND g.academic_year_id = legacy_year
                      AND g.shift_id = legacy_shift
                      AND g.name = candidate
                ) LOOP
                    candidate := item.name || ' (legado ' || suffix || ')';
                    suffix := suffix + 1;
                END LOOP;
                INSERT INTO groups
                    (created_at, updated_at, institution_id, id, academic_year_id,
                     shift_id, grade_level_id, name, status)
                VALUES
                    (now(), now(), item.institution_id, item.id, legacy_year,
                     legacy_shift, legacy_grade, candidate, item.status);
            END LOOP;
        END $$
        """
    )
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM student_groups sg
                LEFT JOIN groups g
                  ON g.institution_id = sg.institution_id AND g.id = sg.id
                WHERE g.id IS NULL
            ) THEN
                RAISE EXCEPTION 'La migración de student_groups a groups quedó incompleta';
            END IF;
        END $$
        """
    )

    op.execute(
        "ALTER TABLE enrollments DROP CONSTRAINT fk_enrollments_institution_id_student_groups"
    )
    op.execute(
        """
        ALTER TABLE enrollments
        ADD CONSTRAINT fk_enrollments_institution_id_groups
        FOREIGN KEY (institution_id, group_id) REFERENCES groups(institution_id, id)
        """
    )
    op.execute(
        "ALTER TABLE enrollment_history "
        "DROP CONSTRAINT fk_enrollment_history_institution_id_student_groups"
    )
    op.execute(
        """
        ALTER TABLE enrollment_history
        ADD CONSTRAINT fk_enrollment_history_institution_id_groups
        FOREIGN KEY (institution_id, group_id) REFERENCES groups(institution_id, id)
        """
    )
    op.execute("DROP TABLE student_groups")

    for table in _ACADEMIC_TABLES:
        _enable_rls(table)

    op.execute(
        """
        INSERT INTO permissions(code, description, delegable)
        VALUES
            ('catalog.read', 'Consultar catálogos académicos', true),
            ('catalog.manage', 'Administrar catálogos académicos', false),
            ('period.manage', 'Administrar periodos académicos', false)
        ON CONFLICT (code) DO NOTHING
        """
    )
    op.execute(
        """
        INSERT INTO role_permissions(institution_id, role_id, permission_code, scope)
        SELECT r.institution_id, r.id, p.code, 'institution'
        FROM roles r CROSS JOIN permissions p
        WHERE r.system_code = 'admin'
          AND p.code IN ('catalog.read', 'catalog.manage', 'period.manage')
        ON CONFLICT DO NOTHING
        """
    )


def downgrade() -> None:
    # Restaura el catálogo provisional de HU-006 conservando los UUID y estados actuales.
    op.execute("ALTER TABLE groups DISABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE TABLE student_groups (
            name text NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            institution_id uuid NOT NULL,
            status text NOT NULL DEFAULT 'active',
            CONSTRAINT ck_student_groups_name CHECK (btrim(name) <> ''),
            CONSTRAINT ck_student_groups_status CHECK (status IN ('active', 'inactive')),
            CONSTRAINT fk_student_groups_institution_id_institutions
                FOREIGN KEY (institution_id) REFERENCES institutions(id),
            CONSTRAINT pk_student_groups PRIMARY KEY (id),
            CONSTRAINT uq_student_groups_institution_id UNIQUE (institution_id, id)
        )
        """
    )
    op.execute(
        "INSERT INTO student_groups(institution_id, id, name, status) "
        "SELECT institution_id, id, name, status FROM groups"
    )

    op.execute("ALTER TABLE enrollments DROP CONSTRAINT fk_enrollments_institution_id_groups")
    op.execute(
        """
        ALTER TABLE enrollments
        ADD CONSTRAINT fk_enrollments_institution_id_student_groups
        FOREIGN KEY (institution_id, group_id) REFERENCES student_groups(institution_id, id)
        """
    )
    op.execute(
        "ALTER TABLE enrollment_history DROP CONSTRAINT fk_enrollment_history_institution_id_groups"
    )
    op.execute(
        """
        ALTER TABLE enrollment_history
        ADD CONSTRAINT fk_enrollment_history_institution_id_student_groups
        FOREIGN KEY (institution_id, group_id) REFERENCES student_groups(institution_id, id)
        """
    )

    op.execute("DROP TABLE subjects")
    op.execute("DROP TABLE groups")
    op.execute("DROP TABLE grade_levels")
    op.execute("DROP TABLE academic_periods")
    op.execute("DROP TABLE academic_years")

    # Retira las referencias sintéticas creadas solo para los grupos legados.
    op.execute(
        "DELETE FROM shifts WHERE id = (md5('edu18:legacy-shift:' || institution_id::text))::uuid"
    )
    op.execute(
        "DELETE FROM campuses "
        "WHERE id = (md5('edu18:legacy-campus:' || institution_id::text))::uuid"
    )

    _enable_rls("student_groups")

    op.execute(
        """
        DELETE FROM role_permissions
        WHERE permission_code IN ('catalog.read', 'catalog.manage', 'period.manage')
        """
    )
    op.execute(
        """
        DELETE FROM permissions
        WHERE code IN ('catalog.read', 'catalog.manage', 'period.manage')
        """
    )
