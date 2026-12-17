"""EDU-27 (HU-013): tablas académicas y de calificaciones canónicas de EDU-10.

Al momento de implementar HU-013, las migraciones de HU-005..HU-012 aún no estaban
en ``main``. Esta migración crea exactamente el subconjunto canónico de
``static/edu10/modelo-oltp.sql`` requerido por ``grade_records`` y
``GET /api/v1/grading-schemes/{id}/results``, con RLS habilitado y forzado.
"""

from alembic import op

revision = "0004_edu27_grading_schema"
down_revision = "0003_edu15"
branch_labels = None
depends_on = None

_TENANT_TABLES = (
    "academic_years",
    "academic_periods",
    "grade_levels",
    "groups",
    "subjects",
    "students",
    "enrollments",
    "teaching_assignments",
    "group_directors",
    "grade_scales",
    "grading_schemes",
    "grading_components",
    "grade_records",
)


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE academic_years (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL REFERENCES institutions(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            year smallint NOT NULL CHECK (year BETWEEN 1900 AND 9999),
            start_date date NOT NULL,
            end_date date NOT NULL CHECK (end_date >= start_date),
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, year),
            EXCLUDE USING gist (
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
            end_date date NOT NULL CHECK (end_date >= start_date),
            weight_percent numeric NOT NULL
                CHECK (weight_percent BETWEEN 0 AND 100 AND scale(weight_percent) <= 2),
            status text NOT NULL DEFAULT 'planned'
                CHECK (status IN ('planned','open','closed','inactive')),
            version integer NOT NULL DEFAULT 1 CHECK (version > 0),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, academic_year_id, name),
            FOREIGN KEY (institution_id, academic_year_id)
                REFERENCES academic_years(institution_id, id),
            EXCLUDE USING gist (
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
            institution_id uuid NOT NULL REFERENCES institutions(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            name text NOT NULL,
            order_index smallint NOT NULL CHECK (order_index >= 0),
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, name)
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
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, academic_year_id, shift_id, name),
            FOREIGN KEY (institution_id, academic_year_id)
                REFERENCES academic_years(institution_id, id),
            FOREIGN KEY (institution_id, shift_id)
                REFERENCES shifts(institution_id, id),
            FOREIGN KEY (institution_id, grade_level_id)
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
            institution_id uuid NOT NULL REFERENCES institutions(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            code text NOT NULL,
            name text NOT NULL,
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, code)
        )
        """
    )

    op.execute(
        """
        CREATE TABLE students (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL REFERENCES institutions(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            external_id text NOT NULL,
            first_name text NOT NULL,
            last_name text NOT NULL,
            birth_date date,
            status text NOT NULL DEFAULT 'active'
                CHECK (status IN ('active','inactive','graduated')),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, external_id)
        )
        """
    )

    op.execute(
        """
        CREATE TABLE enrollments (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            student_id uuid NOT NULL,
            group_id uuid NOT NULL,
            start_date date NOT NULL,
            end_date date CHECK (end_date >= start_date),
            status text NOT NULL DEFAULT 'active'
                CHECK (status IN ('active','withdrawn','completed')),
            CHECK (status = 'active' OR end_date IS NOT NULL),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, student_id, group_id, start_date),
            FOREIGN KEY (institution_id, student_id)
                REFERENCES students(institution_id, id),
            FOREIGN KEY (institution_id, group_id)
                REFERENCES groups(institution_id, id),
            EXCLUDE USING gist (
                institution_id WITH =,
                student_id WITH =,
                daterange(start_date, end_date, '[]') WITH &&
            )
        )
        """
    )
    op.execute(
        "CREATE INDEX enrollments_group_date_idx "
        "ON enrollments(institution_id, group_id, start_date, id)"
    )
    op.execute(
        "CREATE INDEX enrollments_student_idx "
        "ON enrollments(institution_id, student_id, start_date)"
    )

    op.execute(
        """
        CREATE TABLE teaching_assignments (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            teacher_membership_id uuid NOT NULL,
            group_id uuid NOT NULL,
            subject_id uuid NOT NULL,
            start_date date NOT NULL,
            end_date date CHECK (end_date >= start_date),
            status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
            CHECK (status = 'active' OR end_date IS NOT NULL),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, group_id, subject_id, start_date),
            FOREIGN KEY (institution_id, teacher_membership_id)
                REFERENCES memberships(institution_id, id),
            FOREIGN KEY (institution_id, group_id)
                REFERENCES groups(institution_id, id),
            FOREIGN KEY (institution_id, subject_id)
                REFERENCES subjects(institution_id, id),
            EXCLUDE USING gist (
                institution_id WITH =,
                group_id WITH =,
                subject_id WITH =,
                daterange(start_date, end_date, '[]') WITH &&
            )
        )
        """
    )
    op.execute(
        "CREATE INDEX teaching_assignments_teacher_idx "
        "ON teaching_assignments(institution_id, teacher_membership_id, start_date)"
    )
    op.execute(
        "CREATE INDEX teaching_assignments_subject_idx "
        "ON teaching_assignments(institution_id, subject_id)"
    )

    op.execute(
        """
        CREATE TABLE group_directors (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            group_id uuid NOT NULL,
            membership_id uuid NOT NULL,
            start_date date NOT NULL,
            end_date date CHECK (end_date >= start_date),
            PRIMARY KEY (institution_id, group_id, membership_id, start_date),
            FOREIGN KEY (institution_id, group_id)
                REFERENCES groups(institution_id, id),
            FOREIGN KEY (institution_id, membership_id)
                REFERENCES memberships(institution_id, id),
            EXCLUDE USING gist (
                institution_id WITH =,
                group_id WITH =,
                membership_id WITH =,
                daterange(start_date, end_date, '[]') WITH &&
            )
        )
        """
    )
    op.execute(
        "CREATE INDEX group_directors_membership_idx "
        "ON group_directors(institution_id, membership_id, start_date)"
    )

    op.execute(
        """
        CREATE TABLE grade_scales (
            created_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL REFERENCES institutions(id),
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            name text NOT NULL,
            min_value numeric NOT NULL
                CHECK (min_value BETWEEN -999.99 AND 999.99 AND scale(min_value) <= 2),
            max_value numeric NOT NULL
                CHECK (
                    max_value BETWEEN -999.99 AND 999.99
                    AND scale(max_value) <= 2
                    AND min_value < max_value
                ),
            threshold numeric NOT NULL
                CHECK (threshold BETWEEN min_value AND max_value AND scale(threshold) <= 2),
            precision smallint NOT NULL CHECK (precision BETWEEN 0 AND 2),
            CHECK (
                round(min_value, precision) = min_value
                AND round(max_value, precision) = max_value
                AND round(threshold, precision) = threshold
            ),
            PRIMARY KEY (institution_id, id)
        )
        """
    )

    op.execute(
        """
        CREATE TABLE grading_schemes (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            period_id uuid NOT NULL,
            assignment_id uuid NOT NULL,
            scale_id uuid NOT NULL,
            version integer NOT NULL DEFAULT 1 CHECK (version > 0),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, period_id, assignment_id),
            FOREIGN KEY (institution_id, period_id)
                REFERENCES academic_periods(institution_id, id),
            FOREIGN KEY (institution_id, assignment_id)
                REFERENCES teaching_assignments(institution_id, id),
            FOREIGN KEY (institution_id, scale_id)
                REFERENCES grade_scales(institution_id, id)
        )
        """
    )
    op.execute(
        "CREATE INDEX grading_schemes_assignment_idx "
        "ON grading_schemes(institution_id, assignment_id)"
    )
    op.execute(
        "CREATE INDEX grading_schemes_scale_idx ON grading_schemes(institution_id, scale_id)"
    )

    op.execute(
        """
        CREATE TABLE grading_components (
            created_at timestamptz NOT NULL DEFAULT now(),
            updated_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            scheme_id uuid NOT NULL,
            name text NOT NULL,
            weight numeric NOT NULL
                CHECK (weight > 0 AND weight <= 100 AND scale(weight) <= 2),
            required boolean NOT NULL,
            position smallint NOT NULL CHECK (position > 0),
            deadline_at timestamptz,
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, scheme_id, name),
            UNIQUE (institution_id, scheme_id, position),
            FOREIGN KEY (institution_id, scheme_id)
                REFERENCES grading_schemes(institution_id, id)
        )
        """
    )

    op.execute(
        """
        CREATE TABLE grade_records (
            created_at timestamptz NOT NULL DEFAULT now(),
            institution_id uuid NOT NULL,
            id uuid NOT NULL DEFAULT gen_random_uuid(),
            component_id uuid NOT NULL,
            enrollment_id uuid NOT NULL,
            value numeric CHECK (value BETWEEN -999.99 AND 999.99 AND scale(value) <= 2),
            updated_by uuid NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (institution_id, id),
            UNIQUE (institution_id, component_id, enrollment_id),
            FOREIGN KEY (institution_id, component_id)
                REFERENCES grading_components(institution_id, id),
            FOREIGN KEY (institution_id, enrollment_id)
                REFERENCES enrollments(institution_id, id),
            FOREIGN KEY (institution_id, updated_by)
                REFERENCES memberships(institution_id, id)
        )
        """
    )
    op.execute(
        "CREATE INDEX grade_records_enrollment_idx ON grade_records(institution_id, enrollment_id)"
    )

    tenant_expr = "institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid"
    for table in _TENANT_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY tenant_isolation ON {table} "
            f"USING ({tenant_expr}) WITH CHECK ({tenant_expr})"
        )


def downgrade() -> None:
    for table in reversed(_TENANT_TABLES):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
        op.execute(f"DROP TABLE {table}")
