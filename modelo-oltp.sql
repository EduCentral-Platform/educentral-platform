-- EDU-10: propuesta de diseño; ejecutar en base vacía con rol propietario separado.

BEGIN;

CREATE EXTENSION IF NOT EXISTS citext;

CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE institutions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name text NOT NULL,
    slug text NOT NULL,
    timezone text NOT NULL DEFAULT 'America/Bogota',
    logo_ref text,
    primary_color text,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (slug)
);

ALTER TABLE institutions ENABLE ROW LEVEL SECURITY;

ALTER TABLE institutions FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON institutions USING (id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE users (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    email citext NOT NULL,
    password_hash text NOT NULL,
    full_name text NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (email)
);

CREATE TABLE permissions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    code text NOT NULL,
    description text NOT NULL,
    delegable boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (code)
);

CREATE TABLE memberships (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    user_id uuid NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    UNIQUE (institution_id, user_id)
);

ALTER TABLE memberships ENABLE ROW LEVEL SECURITY;

ALTER TABLE memberships FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON memberships USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE roles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    name text NOT NULL,
    is_system boolean NOT NULL DEFAULT false,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, name)
);

ALTER TABLE roles ENABLE ROW LEVEL SECURITY;

ALTER TABLE roles FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON roles USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE role_permissions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    role_id uuid NOT NULL,
    permission_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, role_id) REFERENCES roles (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (permission_id) REFERENCES permissions (id) ON DELETE RESTRICT,
    UNIQUE (institution_id, role_id, permission_id)
);

CREATE INDEX ix_role_permissions_1 ON role_permissions (institution_id, permission_id);

ALTER TABLE role_permissions ENABLE ROW LEVEL SECURITY;

ALTER TABLE role_permissions FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON role_permissions USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE membership_roles (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    membership_id uuid NOT NULL,
    role_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, membership_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, role_id) REFERENCES roles (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, membership_id, role_id)
);

CREATE INDEX ix_membership_roles_1 ON membership_roles (institution_id, permission_id);

CREATE INDEX ix_membership_roles_2 ON membership_roles (institution_id, role_id);

ALTER TABLE membership_roles ENABLE ROW LEVEL SECURITY;

ALTER TABLE membership_roles FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON membership_roles USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE sessions_auth (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    membership_id uuid NOT NULL,
    id_hash text NOT NULL,
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, membership_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, id_hash)
);

CREATE INDEX ix_sessions_auth_1 ON sessions_auth (institution_id, permission_id);

CREATE INDEX ix_sessions_auth_2 ON sessions_auth (institution_id, role_id);

CREATE INDEX ix_sessions_auth_3 ON sessions_auth (institution_id, membership_id);

ALTER TABLE sessions_auth ENABLE ROW LEVEL SECURITY;

ALTER TABLE sessions_auth FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON sessions_auth USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE campuses (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    name text NOT NULL,
    address text,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, name)
);

CREATE INDEX ix_campuses_1 ON campuses (institution_id, permission_id);

CREATE INDEX ix_campuses_2 ON campuses (institution_id, role_id);

CREATE INDEX ix_campuses_3 ON campuses (institution_id, membership_id);

ALTER TABLE campuses ENABLE ROW LEVEL SECURITY;

ALTER TABLE campuses FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON campuses USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE shifts (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    campus_id uuid NOT NULL,
    name text NOT NULL,
    start_time time NOT NULL,
    end_time time NOT NULL CHECK (end_time > start_time),
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, campus_id) REFERENCES campuses (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, campus_id, name)
);

CREATE INDEX ix_shifts_1 ON shifts (institution_id, permission_id);

CREATE INDEX ix_shifts_2 ON shifts (institution_id, role_id);

CREATE INDEX ix_shifts_3 ON shifts (institution_id, membership_id);

ALTER TABLE shifts ENABLE ROW LEVEL SECURITY;

ALTER TABLE shifts FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON shifts USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE academic_years (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    year smallint NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, year)
);

CREATE INDEX ix_academic_years_1 ON academic_years (institution_id, permission_id);

CREATE INDEX ix_academic_years_2 ON academic_years (institution_id, role_id);

CREATE INDEX ix_academic_years_3 ON academic_years (institution_id, membership_id);

ALTER TABLE academic_years ENABLE ROW LEVEL SECURITY;

ALTER TABLE academic_years FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON academic_years USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE academic_periods (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    academic_year_id uuid NOT NULL,
    name text NOT NULL,
    start_date date NOT NULL,
    end_date date NOT NULL CHECK (end_date >= start_date),
    weight_percent numeric(5,2) NOT NULL CHECK (weight_percent BETWEEN 0 AND 100),
    status text NOT NULL DEFAULT 'planned' CHECK (status IN ('planned','open','closed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, academic_year_id) REFERENCES academic_years (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, academic_year_id, name)
);

CREATE INDEX ix_academic_periods_1 ON academic_periods (institution_id, permission_id);

CREATE INDEX ix_academic_periods_2 ON academic_periods (institution_id, role_id);

CREATE INDEX ix_academic_periods_3 ON academic_periods (institution_id, membership_id);

ALTER TABLE academic_periods ENABLE ROW LEVEL SECURITY;

ALTER TABLE academic_periods FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON academic_periods USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE grade_levels (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    name text NOT NULL,
    order_index smallint NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, name)
);

CREATE INDEX ix_grade_levels_1 ON grade_levels (institution_id, permission_id);

CREATE INDEX ix_grade_levels_2 ON grade_levels (institution_id, role_id);

CREATE INDEX ix_grade_levels_3 ON grade_levels (institution_id, membership_id);

ALTER TABLE grade_levels ENABLE ROW LEVEL SECURITY;

ALTER TABLE grade_levels FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON grade_levels USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE groups (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    shift_id uuid NOT NULL,
    grade_level_id uuid NOT NULL,
    academic_year_id uuid NOT NULL,
    name text NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, shift_id) REFERENCES shifts (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, grade_level_id) REFERENCES grade_levels (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, academic_year_id) REFERENCES academic_years (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, shift_id, academic_year_id, name)
);

CREATE INDEX ix_groups_1 ON groups (institution_id, permission_id);

CREATE INDEX ix_groups_2 ON groups (institution_id, role_id);

CREATE INDEX ix_groups_3 ON groups (institution_id, membership_id);

CREATE INDEX ix_groups_4 ON groups (institution_id, grade_level_id);

CREATE INDEX ix_groups_5 ON groups (institution_id, academic_year_id);

ALTER TABLE groups ENABLE ROW LEVEL SECURITY;

ALTER TABLE groups FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON groups USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE subjects (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    name text NOT NULL,
    code text NOT NULL,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, code)
);

CREATE INDEX ix_subjects_1 ON subjects (institution_id, permission_id);

CREATE INDEX ix_subjects_2 ON subjects (institution_id, role_id);

CREATE INDEX ix_subjects_3 ON subjects (institution_id, membership_id);

CREATE INDEX ix_subjects_4 ON subjects (institution_id, grade_level_id);

CREATE INDEX ix_subjects_5 ON subjects (institution_id, academic_year_id);

ALTER TABLE subjects ENABLE ROW LEVEL SECURITY;

ALTER TABLE subjects FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON subjects USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE students (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    external_id text NOT NULL,
    first_name text NOT NULL,
    last_name text NOT NULL,
    birth_date date,
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive','graduated')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, external_id)
);

CREATE INDEX ix_students_1 ON students (institution_id, permission_id);

CREATE INDEX ix_students_2 ON students (institution_id, role_id);

CREATE INDEX ix_students_3 ON students (institution_id, membership_id);

CREATE INDEX ix_students_4 ON students (institution_id, grade_level_id);

CREATE INDEX ix_students_5 ON students (institution_id, academic_year_id);

ALTER TABLE students ENABLE ROW LEVEL SECURITY;

ALTER TABLE students FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON students USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE enrollments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    student_id uuid NOT NULL,
    group_id uuid NOT NULL,
    start_date date NOT NULL,
    end_date date CHECK (end_date >= start_date),
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','withdrawn','completed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, student_id) REFERENCES students (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, group_id) REFERENCES groups (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, student_id, group_id, start_date),
    EXCLUDE USING gist (institution_id WITH =, student_id WITH =, daterange(start_date, end_date, '[]') WITH &&)
);

CREATE INDEX ix_enrollments_1 ON enrollments (institution_id, group_id, status);

CREATE INDEX ix_enrollments_2 ON enrollments (institution_id, group_id);

ALTER TABLE enrollments ENABLE ROW LEVEL SECURITY;

ALTER TABLE enrollments FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON enrollments USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE teaching_assignments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    teacher_membership_id uuid NOT NULL,
    group_id uuid NOT NULL,
    subject_id uuid NOT NULL,
    start_date date NOT NULL,
    end_date date CHECK (end_date >= start_date),
    status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, teacher_membership_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, group_id) REFERENCES groups (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, subject_id) REFERENCES subjects (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, teacher_membership_id, group_id, subject_id, start_date)
);

CREATE INDEX ix_teaching_assignments_1 ON teaching_assignments (institution_id, permission_id);

CREATE INDEX ix_teaching_assignments_2 ON teaching_assignments (institution_id, role_id);

CREATE INDEX ix_teaching_assignments_3 ON teaching_assignments (institution_id, membership_id);

CREATE INDEX ix_teaching_assignments_4 ON teaching_assignments (institution_id, grade_level_id);

CREATE INDEX ix_teaching_assignments_5 ON teaching_assignments (institution_id, academic_year_id);

CREATE INDEX ix_teaching_assignments_6 ON teaching_assignments (institution_id, group_id);

CREATE INDEX ix_teaching_assignments_7 ON teaching_assignments (institution_id, subject_id);

ALTER TABLE teaching_assignments ENABLE ROW LEVEL SECURITY;

ALTER TABLE teaching_assignments FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON teaching_assignments USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE group_directors (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    group_id uuid NOT NULL,
    membership_id uuid NOT NULL,
    start_date date NOT NULL,
    end_date date CHECK (end_date >= start_date),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, group_id) REFERENCES groups (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, membership_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, group_id, membership_id, start_date)
);

CREATE INDEX ix_group_directors_1 ON group_directors (institution_id, permission_id);

CREATE INDEX ix_group_directors_2 ON group_directors (institution_id, role_id);

CREATE INDEX ix_group_directors_3 ON group_directors (institution_id, membership_id);

CREATE INDEX ix_group_directors_4 ON group_directors (institution_id, grade_level_id);

CREATE INDEX ix_group_directors_5 ON group_directors (institution_id, academic_year_id);

CREATE INDEX ix_group_directors_6 ON group_directors (institution_id, group_id);

CREATE INDEX ix_group_directors_7 ON group_directors (institution_id, subject_id);

CREATE INDEX ix_group_directors_8 ON group_directors (institution_id, membership_id);

ALTER TABLE group_directors ENABLE ROW LEVEL SECURITY;

ALTER TABLE group_directors FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON group_directors USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE class_sessions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    assignment_id uuid NOT NULL,
    session_date date NOT NULL,
    block smallint NOT NULL CHECK (block > 0),
    deadline_at timestamptz,
    status text NOT NULL DEFAULT 'scheduled' CHECK (status IN ('scheduled','cancelled','completed')),
    cancelled_reason text,
    confirmed_at timestamptz,
    version integer NOT NULL DEFAULT 1 CHECK (version > 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, assignment_id) REFERENCES teaching_assignments (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, assignment_id, session_date, block)
);

CREATE INDEX ix_class_sessions_1 ON class_sessions (institution_id, session_date, status);

ALTER TABLE class_sessions ENABLE ROW LEVEL SECURITY;

ALTER TABLE class_sessions FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON class_sessions USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE attendance_records (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    session_id uuid NOT NULL,
    enrollment_id uuid NOT NULL,
    status text NOT NULL CHECK (status IN ('present','absent','late','justified')),
    note text,
    confirmed_at timestamptz,
    confirmed_by uuid,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, session_id) REFERENCES class_sessions (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, enrollment_id) REFERENCES enrollments (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, confirmed_by) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, session_id, enrollment_id)
);

CREATE INDEX ix_attendance_records_1 ON attendance_records (institution_id, permission_id);

CREATE INDEX ix_attendance_records_2 ON attendance_records (institution_id, role_id);

CREATE INDEX ix_attendance_records_3 ON attendance_records (institution_id, membership_id);

CREATE INDEX ix_attendance_records_4 ON attendance_records (institution_id, grade_level_id);

CREATE INDEX ix_attendance_records_5 ON attendance_records (institution_id, academic_year_id);

CREATE INDEX ix_attendance_records_6 ON attendance_records (institution_id, group_id);

CREATE INDEX ix_attendance_records_7 ON attendance_records (institution_id, subject_id);

CREATE INDEX ix_attendance_records_8 ON attendance_records (institution_id, membership_id);

CREATE INDEX ix_attendance_records_9 ON attendance_records (institution_id, enrollment_id);

CREATE INDEX ix_attendance_records_10 ON attendance_records (institution_id, confirmed_by);

ALTER TABLE attendance_records ENABLE ROW LEVEL SECURITY;

ALTER TABLE attendance_records FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON attendance_records USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE grade_scales (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    name text NOT NULL,
    min_value numeric(5,2) NOT NULL,
    max_value numeric(5,2) NOT NULL CHECK (max_value > min_value),
    threshold numeric(5,2) NOT NULL CHECK (threshold BETWEEN min_value AND max_value),
    precision smallint NOT NULL CHECK (precision BETWEEN 0 AND 2),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    UNIQUE (institution_id, name)
);

CREATE INDEX ix_grade_scales_1 ON grade_scales (institution_id, permission_id);

CREATE INDEX ix_grade_scales_2 ON grade_scales (institution_id, role_id);

CREATE INDEX ix_grade_scales_3 ON grade_scales (institution_id, membership_id);

CREATE INDEX ix_grade_scales_4 ON grade_scales (institution_id, grade_level_id);

CREATE INDEX ix_grade_scales_5 ON grade_scales (institution_id, academic_year_id);

CREATE INDEX ix_grade_scales_6 ON grade_scales (institution_id, group_id);

CREATE INDEX ix_grade_scales_7 ON grade_scales (institution_id, subject_id);

CREATE INDEX ix_grade_scales_8 ON grade_scales (institution_id, membership_id);

CREATE INDEX ix_grade_scales_9 ON grade_scales (institution_id, enrollment_id);

CREATE INDEX ix_grade_scales_10 ON grade_scales (institution_id, confirmed_by);

ALTER TABLE grade_scales ENABLE ROW LEVEL SECURITY;

ALTER TABLE grade_scales FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON grade_scales USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE grading_schemes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    period_id uuid NOT NULL,
    assignment_id uuid NOT NULL,
    scale_id uuid NOT NULL,
    version integer NOT NULL DEFAULT 1 CHECK (version > 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, period_id) REFERENCES academic_periods (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, assignment_id) REFERENCES teaching_assignments (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, scale_id) REFERENCES grade_scales (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, period_id, assignment_id)
);

CREATE INDEX ix_grading_schemes_1 ON grading_schemes (institution_id, permission_id);

CREATE INDEX ix_grading_schemes_2 ON grading_schemes (institution_id, role_id);

CREATE INDEX ix_grading_schemes_3 ON grading_schemes (institution_id, membership_id);

CREATE INDEX ix_grading_schemes_4 ON grading_schemes (institution_id, grade_level_id);

CREATE INDEX ix_grading_schemes_5 ON grading_schemes (institution_id, academic_year_id);

CREATE INDEX ix_grading_schemes_6 ON grading_schemes (institution_id, group_id);

CREATE INDEX ix_grading_schemes_7 ON grading_schemes (institution_id, subject_id);

CREATE INDEX ix_grading_schemes_8 ON grading_schemes (institution_id, membership_id);

CREATE INDEX ix_grading_schemes_9 ON grading_schemes (institution_id, enrollment_id);

CREATE INDEX ix_grading_schemes_10 ON grading_schemes (institution_id, confirmed_by);

CREATE INDEX ix_grading_schemes_11 ON grading_schemes (institution_id, assignment_id);

CREATE INDEX ix_grading_schemes_12 ON grading_schemes (institution_id, scale_id);

ALTER TABLE grading_schemes ENABLE ROW LEVEL SECURITY;

ALTER TABLE grading_schemes FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON grading_schemes USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE grading_components (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    scheme_id uuid NOT NULL,
    name text NOT NULL,
    weight numeric(5,2) NOT NULL CHECK (weight > 0 AND weight <= 100),
    required boolean NOT NULL DEFAULT true,
    position smallint NOT NULL CHECK (position > 0),
    deadline_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, scheme_id) REFERENCES grading_schemes (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, scheme_id, name),
    UNIQUE (institution_id, scheme_id, position)
);

CREATE INDEX ix_grading_components_1 ON grading_components (institution_id, permission_id);

CREATE INDEX ix_grading_components_2 ON grading_components (institution_id, role_id);

CREATE INDEX ix_grading_components_3 ON grading_components (institution_id, membership_id);

CREATE INDEX ix_grading_components_4 ON grading_components (institution_id, grade_level_id);

CREATE INDEX ix_grading_components_5 ON grading_components (institution_id, academic_year_id);

CREATE INDEX ix_grading_components_6 ON grading_components (institution_id, group_id);

CREATE INDEX ix_grading_components_7 ON grading_components (institution_id, subject_id);

CREATE INDEX ix_grading_components_8 ON grading_components (institution_id, membership_id);

CREATE INDEX ix_grading_components_9 ON grading_components (institution_id, enrollment_id);

CREATE INDEX ix_grading_components_10 ON grading_components (institution_id, confirmed_by);

CREATE INDEX ix_grading_components_11 ON grading_components (institution_id, assignment_id);

CREATE INDEX ix_grading_components_12 ON grading_components (institution_id, scale_id);

ALTER TABLE grading_components ENABLE ROW LEVEL SECURITY;

ALTER TABLE grading_components FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON grading_components USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE grade_records (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    component_id uuid NOT NULL,
    enrollment_id uuid NOT NULL,
    value numeric(5,2),
    updated_by uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, component_id) REFERENCES grading_components (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, enrollment_id) REFERENCES enrollments (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, updated_by) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, component_id, enrollment_id)
);

CREATE INDEX ix_grade_records_1 ON grade_records (institution_id, permission_id);

CREATE INDEX ix_grade_records_2 ON grade_records (institution_id, role_id);

CREATE INDEX ix_grade_records_3 ON grade_records (institution_id, membership_id);

CREATE INDEX ix_grade_records_4 ON grade_records (institution_id, grade_level_id);

CREATE INDEX ix_grade_records_5 ON grade_records (institution_id, academic_year_id);

CREATE INDEX ix_grade_records_6 ON grade_records (institution_id, group_id);

CREATE INDEX ix_grade_records_7 ON grade_records (institution_id, subject_id);

CREATE INDEX ix_grade_records_8 ON grade_records (institution_id, membership_id);

CREATE INDEX ix_grade_records_9 ON grade_records (institution_id, enrollment_id);

CREATE INDEX ix_grade_records_10 ON grade_records (institution_id, confirmed_by);

CREATE INDEX ix_grade_records_11 ON grade_records (institution_id, assignment_id);

CREATE INDEX ix_grade_records_12 ON grade_records (institution_id, scale_id);

CREATE INDEX ix_grade_records_13 ON grade_records (institution_id, enrollment_id);

CREATE INDEX ix_grade_records_14 ON grade_records (institution_id, updated_by);

ALTER TABLE grade_records ENABLE ROW LEVEL SECURITY;

ALTER TABLE grade_records FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON grade_records USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE period_revisions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    period_id uuid NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    closed_at timestamptz NOT NULL DEFAULT now(),
    closed_by uuid NOT NULL,
    reopened_at timestamptz,
    reopen_reason text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, period_id) REFERENCES academic_periods (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, closed_by) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, period_id, version)
);

CREATE INDEX ix_period_revisions_1 ON period_revisions (institution_id, permission_id);

CREATE INDEX ix_period_revisions_2 ON period_revisions (institution_id, role_id);

CREATE INDEX ix_period_revisions_3 ON period_revisions (institution_id, membership_id);

CREATE INDEX ix_period_revisions_4 ON period_revisions (institution_id, grade_level_id);

CREATE INDEX ix_period_revisions_5 ON period_revisions (institution_id, academic_year_id);

CREATE INDEX ix_period_revisions_6 ON period_revisions (institution_id, group_id);

CREATE INDEX ix_period_revisions_7 ON period_revisions (institution_id, subject_id);

CREATE INDEX ix_period_revisions_8 ON period_revisions (institution_id, membership_id);

CREATE INDEX ix_period_revisions_9 ON period_revisions (institution_id, enrollment_id);

CREATE INDEX ix_period_revisions_10 ON period_revisions (institution_id, confirmed_by);

CREATE INDEX ix_period_revisions_11 ON period_revisions (institution_id, assignment_id);

CREATE INDEX ix_period_revisions_12 ON period_revisions (institution_id, scale_id);

CREATE INDEX ix_period_revisions_13 ON period_revisions (institution_id, enrollment_id);

CREATE INDEX ix_period_revisions_14 ON period_revisions (institution_id, updated_by);

CREATE INDEX ix_period_revisions_15 ON period_revisions (institution_id, closed_by);

ALTER TABLE period_revisions ENABLE ROW LEVEL SECURITY;

ALTER TABLE period_revisions FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON period_revisions USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE bulletin_snapshots (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    revision_id uuid NOT NULL,
    student_id uuid NOT NULL,
    payload jsonb NOT NULL CHECK (jsonb_typeof(payload) = 'object'),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, revision_id) REFERENCES period_revisions (institution_id, id) ON DELETE RESTRICT,
    FOREIGN KEY (institution_id, student_id) REFERENCES students (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, revision_id, student_id)
);

CREATE INDEX ix_bulletin_snapshots_1 ON bulletin_snapshots (institution_id, permission_id);

CREATE INDEX ix_bulletin_snapshots_2 ON bulletin_snapshots (institution_id, role_id);

CREATE INDEX ix_bulletin_snapshots_3 ON bulletin_snapshots (institution_id, membership_id);

CREATE INDEX ix_bulletin_snapshots_4 ON bulletin_snapshots (institution_id, grade_level_id);

CREATE INDEX ix_bulletin_snapshots_5 ON bulletin_snapshots (institution_id, academic_year_id);

CREATE INDEX ix_bulletin_snapshots_6 ON bulletin_snapshots (institution_id, group_id);

CREATE INDEX ix_bulletin_snapshots_7 ON bulletin_snapshots (institution_id, subject_id);

CREATE INDEX ix_bulletin_snapshots_8 ON bulletin_snapshots (institution_id, membership_id);

CREATE INDEX ix_bulletin_snapshots_9 ON bulletin_snapshots (institution_id, enrollment_id);

CREATE INDEX ix_bulletin_snapshots_10 ON bulletin_snapshots (institution_id, confirmed_by);

CREATE INDEX ix_bulletin_snapshots_11 ON bulletin_snapshots (institution_id, assignment_id);

CREATE INDEX ix_bulletin_snapshots_12 ON bulletin_snapshots (institution_id, scale_id);

CREATE INDEX ix_bulletin_snapshots_13 ON bulletin_snapshots (institution_id, enrollment_id);

CREATE INDEX ix_bulletin_snapshots_14 ON bulletin_snapshots (institution_id, updated_by);

CREATE INDEX ix_bulletin_snapshots_15 ON bulletin_snapshots (institution_id, closed_by);

CREATE INDEX ix_bulletin_snapshots_16 ON bulletin_snapshots (institution_id, student_id);

ALTER TABLE bulletin_snapshots ENABLE ROW LEVEL SECURITY;

ALTER TABLE bulletin_snapshots FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON bulletin_snapshots USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE report_cards (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    snapshot_id uuid NOT NULL,
    pdf bytea NOT NULL CHECK (octet_length(pdf) BETWEEN 1 AND 5242880),
    checksum char(64) NOT NULL CHECK (checksum ~ '^[0-9a-f]{64}$'),
    generated_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, snapshot_id) REFERENCES bulletin_snapshots (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, snapshot_id)
);

CREATE INDEX ix_report_cards_1 ON report_cards (institution_id, permission_id);

CREATE INDEX ix_report_cards_2 ON report_cards (institution_id, role_id);

CREATE INDEX ix_report_cards_3 ON report_cards (institution_id, membership_id);

CREATE INDEX ix_report_cards_4 ON report_cards (institution_id, grade_level_id);

CREATE INDEX ix_report_cards_5 ON report_cards (institution_id, academic_year_id);

CREATE INDEX ix_report_cards_6 ON report_cards (institution_id, group_id);

CREATE INDEX ix_report_cards_7 ON report_cards (institution_id, subject_id);

CREATE INDEX ix_report_cards_8 ON report_cards (institution_id, membership_id);

CREATE INDEX ix_report_cards_9 ON report_cards (institution_id, enrollment_id);

CREATE INDEX ix_report_cards_10 ON report_cards (institution_id, confirmed_by);

CREATE INDEX ix_report_cards_11 ON report_cards (institution_id, assignment_id);

CREATE INDEX ix_report_cards_12 ON report_cards (institution_id, scale_id);

CREATE INDEX ix_report_cards_13 ON report_cards (institution_id, enrollment_id);

CREATE INDEX ix_report_cards_14 ON report_cards (institution_id, updated_by);

CREATE INDEX ix_report_cards_15 ON report_cards (institution_id, closed_by);

CREATE INDEX ix_report_cards_16 ON report_cards (institution_id, student_id);

ALTER TABLE report_cards ENABLE ROW LEVEL SECURITY;

ALTER TABLE report_cards FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON report_cards USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE audit_log (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    actor_membership_id uuid,
    action text NOT NULL,
    entity text NOT NULL,
    entity_id uuid,
    result text NOT NULL CHECK (result IN ('success','denied','error')),
    request_id text NOT NULL,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, actor_membership_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT
);

CREATE INDEX ix_audit_log_1 ON audit_log (institution_id, created_at);

CREATE INDEX ix_audit_log_2 ON audit_log (institution_id, actor_membership_id);

ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;

ALTER TABLE audit_log FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON audit_log USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE import_jobs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    actor_id uuid NOT NULL,
    checksum text NOT NULL,
    status text NOT NULL CHECK (status IN ('preview','confirmed','failed')),
    counts jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, actor_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, checksum)
);

CREATE INDEX ix_import_jobs_1 ON import_jobs (institution_id, permission_id);

CREATE INDEX ix_import_jobs_2 ON import_jobs (institution_id, role_id);

CREATE INDEX ix_import_jobs_3 ON import_jobs (institution_id, membership_id);

CREATE INDEX ix_import_jobs_4 ON import_jobs (institution_id, grade_level_id);

CREATE INDEX ix_import_jobs_5 ON import_jobs (institution_id, academic_year_id);

CREATE INDEX ix_import_jobs_6 ON import_jobs (institution_id, group_id);

CREATE INDEX ix_import_jobs_7 ON import_jobs (institution_id, subject_id);

CREATE INDEX ix_import_jobs_8 ON import_jobs (institution_id, membership_id);

CREATE INDEX ix_import_jobs_9 ON import_jobs (institution_id, enrollment_id);

CREATE INDEX ix_import_jobs_10 ON import_jobs (institution_id, confirmed_by);

CREATE INDEX ix_import_jobs_11 ON import_jobs (institution_id, assignment_id);

CREATE INDEX ix_import_jobs_12 ON import_jobs (institution_id, scale_id);

CREATE INDEX ix_import_jobs_13 ON import_jobs (institution_id, enrollment_id);

CREATE INDEX ix_import_jobs_14 ON import_jobs (institution_id, updated_by);

CREATE INDEX ix_import_jobs_15 ON import_jobs (institution_id, closed_by);

CREATE INDEX ix_import_jobs_16 ON import_jobs (institution_id, student_id);

CREATE INDEX ix_import_jobs_17 ON import_jobs (institution_id, actor_id);

ALTER TABLE import_jobs ENABLE ROW LEVEL SECURITY;

ALTER TABLE import_jobs FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON import_jobs USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE TABLE idempotency_keys (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id uuid NOT NULL REFERENCES institutions(id),
    operation text NOT NULL,
    key text NOT NULL,
    request_hash text NOT NULL,
    response jsonb NOT NULL,
    actor_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (institution_id, id),
    FOREIGN KEY (institution_id, actor_id) REFERENCES memberships (institution_id, id) ON DELETE RESTRICT,
    UNIQUE (institution_id, actor_id, operation, key)
);

CREATE INDEX ix_idempotency_keys_1 ON idempotency_keys (institution_id, permission_id);

CREATE INDEX ix_idempotency_keys_2 ON idempotency_keys (institution_id, role_id);

CREATE INDEX ix_idempotency_keys_3 ON idempotency_keys (institution_id, membership_id);

CREATE INDEX ix_idempotency_keys_4 ON idempotency_keys (institution_id, grade_level_id);

CREATE INDEX ix_idempotency_keys_5 ON idempotency_keys (institution_id, academic_year_id);

CREATE INDEX ix_idempotency_keys_6 ON idempotency_keys (institution_id, group_id);

CREATE INDEX ix_idempotency_keys_7 ON idempotency_keys (institution_id, subject_id);

CREATE INDEX ix_idempotency_keys_8 ON idempotency_keys (institution_id, membership_id);

CREATE INDEX ix_idempotency_keys_9 ON idempotency_keys (institution_id, enrollment_id);

CREATE INDEX ix_idempotency_keys_10 ON idempotency_keys (institution_id, confirmed_by);

CREATE INDEX ix_idempotency_keys_11 ON idempotency_keys (institution_id, assignment_id);

CREATE INDEX ix_idempotency_keys_12 ON idempotency_keys (institution_id, scale_id);

CREATE INDEX ix_idempotency_keys_13 ON idempotency_keys (institution_id, enrollment_id);

CREATE INDEX ix_idempotency_keys_14 ON idempotency_keys (institution_id, updated_by);

CREATE INDEX ix_idempotency_keys_15 ON idempotency_keys (institution_id, closed_by);

CREATE INDEX ix_idempotency_keys_16 ON idempotency_keys (institution_id, student_id);

CREATE INDEX ix_idempotency_keys_17 ON idempotency_keys (institution_id, actor_id);

ALTER TABLE idempotency_keys ENABLE ROW LEVEL SECURITY;

ALTER TABLE idempotency_keys FORCE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON idempotency_keys USING (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid) WITH CHECK (institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid);

CREATE FUNCTION reject_history_mutation() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'immutable history'; END; $$;

CREATE TRIGGER immutable_audit_log BEFORE UPDATE OR DELETE ON audit_log FOR EACH ROW EXECUTE FUNCTION reject_history_mutation();

CREATE TRIGGER immutable_bulletin_snapshots BEFORE UPDATE OR DELETE ON bulletin_snapshots FOR EACH ROW EXECUTE FUNCTION reject_history_mutation();

CREATE TRIGGER immutable_report_cards BEFORE UPDATE OR DELETE ON report_cards FOR EACH ROW EXECUTE FUNCTION reject_history_mutation();

CREATE FUNCTION touch_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN NEW.updated_at = now(); RETURN NEW; END; $$;

CREATE TRIGGER touch_institutions BEFORE UPDATE ON institutions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_users BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_permissions BEFORE UPDATE ON permissions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_memberships BEFORE UPDATE ON memberships FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_roles BEFORE UPDATE ON roles FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_role_permissions BEFORE UPDATE ON role_permissions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_membership_roles BEFORE UPDATE ON membership_roles FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_sessions_auth BEFORE UPDATE ON sessions_auth FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_campuses BEFORE UPDATE ON campuses FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_shifts BEFORE UPDATE ON shifts FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_academic_years BEFORE UPDATE ON academic_years FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_academic_periods BEFORE UPDATE ON academic_periods FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_grade_levels BEFORE UPDATE ON grade_levels FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_groups BEFORE UPDATE ON groups FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_subjects BEFORE UPDATE ON subjects FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_students BEFORE UPDATE ON students FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_enrollments BEFORE UPDATE ON enrollments FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_teaching_assignments BEFORE UPDATE ON teaching_assignments FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_group_directors BEFORE UPDATE ON group_directors FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_class_sessions BEFORE UPDATE ON class_sessions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_attendance_records BEFORE UPDATE ON attendance_records FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_grade_scales BEFORE UPDATE ON grade_scales FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_grading_schemes BEFORE UPDATE ON grading_schemes FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_grading_components BEFORE UPDATE ON grading_components FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_grade_records BEFORE UPDATE ON grade_records FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_period_revisions BEFORE UPDATE ON period_revisions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_import_jobs BEFORE UPDATE ON import_jobs FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE TRIGGER touch_idempotency_keys BEFORE UPDATE ON idempotency_keys FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

COMMIT;
