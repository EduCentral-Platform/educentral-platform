"""EDU-21 (HT-003): tabla append-only audit_log, índices, trigger y RLS.

Alineada con ``static/edu10/modelo-oltp.sql`` y ADR-002.
Política de aislamiento:
- ``SELECT``: restringido estrictamente al ``app.institution_id`` de la transacción.
  Ningún tenant puede leer eventos de otro tenant ni eventos globales pre-auth.
- ``INSERT``: permite ``institution_id IS NULL`` (eventos pre-auth como login fallido)
  o el ``app.institution_id`` activo de la transacción.
- ``UPDATE`` / ``DELETE``: bloqueados por el trigger ``audit_log_append_only``
  (``SQLSTATE 55000``).
"""

from alembic import op

revision = "0004_edu21_audit_and_rls"
down_revision = "0003_edu15"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE audit_log (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            institution_id uuid REFERENCES institutions(id),
            actor_user_id uuid REFERENCES users(id),
            action text NOT NULL CHECK (char_length(action) BETWEEN 1 AND 120),
            entity_type text NOT NULL CHECK (char_length(entity_type) BETWEEN 1 AND 80),
            entity_id uuid,
            result text NOT NULL CHECK (result IN ('success','denied','error')),
            request_id text NOT NULL CHECK (char_length(request_id) BETWEEN 1 AND 64),
            metadata jsonb CHECK (metadata IS NULL OR jsonb_typeof(metadata) = 'object'),
            created_at timestamptz NOT NULL DEFAULT now(),
            FOREIGN KEY (institution_id, actor_user_id)
                REFERENCES memberships(institution_id, user_id)
        )
        """
    )

    op.execute(
        "CREATE INDEX audit_log_tenant_time_idx ON audit_log(institution_id, created_at DESC, id)"
    )
    op.execute("CREATE INDEX audit_log_request_idx ON audit_log(request_id)")
    op.execute(
        "CREATE INDEX audit_log_entity_idx "
        "ON audit_log(institution_id, entity_id) WHERE entity_id IS NOT NULL"
    )
    op.execute(
        "CREATE INDEX audit_log_action_idx ON audit_log(institution_id, action, created_at DESC)"
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION reject_history_mutation() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'Immutable history in %', TG_TABLE_NAME USING ERRCODE = '55000';
        END;
        $$
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_log_append_only
            BEFORE UPDATE OR DELETE ON audit_log
            FOR EACH ROW EXECUTE FUNCTION reject_history_mutation()
        """
    )

    tenant_expr = "institution_id = NULLIF(current_setting('app.institution_id', true), '')::uuid"
    op.execute("ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE audit_log FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY audit_log_tenant_select ON audit_log FOR SELECT USING ({tenant_expr})"
    )
    op.execute(
        f"CREATE POLICY audit_log_tenant_insert ON audit_log "
        f"FOR INSERT WITH CHECK (institution_id IS NULL OR {tenant_expr})"
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS audit_log_tenant_insert ON audit_log")
    op.execute("DROP POLICY IF EXISTS audit_log_tenant_select ON audit_log")
    op.execute("ALTER TABLE audit_log NO FORCE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE audit_log DISABLE ROW LEVEL SECURITY")
    op.execute("DROP TRIGGER IF EXISTS audit_log_append_only ON audit_log")
    op.execute("DROP TABLE audit_log")
    op.execute("DROP FUNCTION IF EXISTS reject_history_mutation()")
