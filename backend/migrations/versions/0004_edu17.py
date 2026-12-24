"""EDU-17"""

import sqlalchemy as sa
from alembic import op

revision = "0004_edu17"
down_revision = "0003_edu15"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "institution_admin_guards",
        sa.Column("institution_id", sa.UUID(), nullable=False),
        sa.Column("initialized", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.ForeignKeyConstraint(
            ["institution_id"],
            ["institutions.id"],
            name=op.f("fk_institution_admin_guards_institution_id_institutions"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("institution_id", name=op.f("pk_institution_admin_guards")),
    )
    op.create_table(
        "membership_events",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("institution_id", sa.Uuid(), nullable=False),
        sa.Column("membership_id", sa.Uuid(), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("db_actor", sa.Text(), server_default=sa.text("session_user"), nullable=False),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("clock_timestamp()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('active','inactive')", name=op.f("ck_membership_events_status")
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "actor_user_id"],
            ["memberships.institution_id", "memberships.user_id"],
            name="fk_membership_events_actor",
        ),
        sa.ForeignKeyConstraint(
            ["institution_id", "membership_id"],
            ["memberships.institution_id", "memberships.id"],
            name="fk_membership_events_target",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_membership_events")),
    )
    op.create_index(
        "ix_membership_events_timeline",
        "membership_events",
        ["institution_id", "membership_id", "occurred_at"],
        unique=False,
    )
    op.create_check_constraint(
        op.f("ck_users_email_format"),
        "users",
        "char_length(email::text) BETWEEN 3 AND 254 AND email::text !~ '[[:space:]]'",
    )
    op.execute("""
    ALTER TABLE membership_events ENABLE ROW LEVEL SECURITY;
    ALTER TABLE membership_events FORCE ROW LEVEL SECURITY;
    CREATE POLICY write_membership_events ON membership_events FOR INSERT
      WITH CHECK (pg_trigger_depth() > 0 AND
        institution_id = NULLIF(current_setting('app.institution_id',true),'')::uuid);
    CREATE POLICY read_membership_events ON membership_events FOR SELECT
      USING (institution_id = NULLIF(current_setting('app.institution_id',true),'')::uuid);
    ALTER TABLE institution_admin_guards ENABLE ROW LEVEL SECURITY;

    CREATE VIEW institution_members WITH (security_invoker=true,security_barrier=true) AS
      SELECT m.id, m.user_id, u.full_name, u.email::text AS email, m.status,
             ARRAY(SELECT mr.role_id FROM public.membership_roles mr
                   WHERE mr.institution_id=m.institution_id AND mr.membership_id=m.id
                   ORDER BY mr.role_id) AS role_ids
      FROM public.memberships m JOIN public.users u ON u.id=m.user_id
      WHERE m.institution_id=NULLIF(current_setting('app.institution_id',true),'')::uuid;

    CREATE FUNCTION public.edu17_check_admin(tenant uuid) RETURNS void
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
    DECLARE protected boolean;
    BEGIN
      -- El UPSERT serializa cambios de administradores, incluso durante el alta inicial.
      INSERT INTO public.institution_admin_guards AS g (institution_id) VALUES (tenant)
        ON CONFLICT (institution_id) DO UPDATE SET initialized=g.initialized
        RETURNING initialized INTO protected;

      IF EXISTS (
        SELECT 1 FROM public.roles r
        JOIN public.membership_roles mr
          ON (mr.institution_id,mr.role_id)=(r.institution_id,r.id)
        JOIN public.memberships m
          ON (m.institution_id,m.id)=(mr.institution_id,mr.membership_id)
        JOIN public.users u ON u.id=m.user_id
        WHERE r.institution_id=tenant AND r.system_code='admin'
          AND r.status='active' AND m.status='active' AND u.status='active'
      ) THEN
        IF NOT protected THEN
          UPDATE public.institution_admin_guards SET initialized=true
            WHERE institution_id=tenant;
        END IF;
      ELSIF protected THEN
        RAISE EXCEPTION 'LAST_ADMIN' USING ERRCODE='23514', CONSTRAINT='last_admin';
      END IF;
    END $$;
    REVOKE ALL ON FUNCTION public.edu17_check_admin(uuid) FROM PUBLIC;

    CREATE FUNCTION public.edu17_check_change() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
    DECLARE tenant uuid;
    BEGIN
      IF TG_TABLE_NAME='users' THEN
        IF NEW.status <> 'active' THEN
          UPDATE public.auth_sessions SET revoked_at=clock_timestamp()
            WHERE user_id=NEW.id AND revoked_at IS NULL;
        END IF;
        FOR tenant IN SELECT institution_id FROM public.memberships
            WHERE user_id=NEW.id ORDER BY institution_id LOOP
          PERFORM public.edu17_check_admin(tenant);
        END LOOP;
      ELSE
        IF TG_OP='UPDATE' AND NEW.institution_id<>OLD.institution_id THEN
          RAISE EXCEPTION 'INSTITUTION_IMMUTABLE' USING ERRCODE='23514';
        END IF;
        IF TG_OP='DELETE' THEN
          PERFORM public.edu17_check_admin(OLD.institution_id);
        ELSE
          PERFORM public.edu17_check_admin(NEW.institution_id);
        END IF;
      END IF;
      RETURN NULL;
    END $$;
    REVOKE ALL ON FUNCTION public.edu17_check_change() FROM PUBLIC;

    CREATE TRIGGER edu17_account AFTER UPDATE OF status ON users
      FOR EACH ROW WHEN (OLD.status IS DISTINCT FROM NEW.status)
      EXECUTE FUNCTION public.edu17_check_change();
    CREATE TRIGGER edu17_role AFTER UPDATE OF system_code,status,institution_id ON roles
      FOR EACH ROW EXECUTE FUNCTION public.edu17_check_change();
    CREATE TRIGGER edu17_assignment AFTER INSERT OR UPDATE OR DELETE ON membership_roles
      FOR EACH ROW EXECUTE FUNCTION public.edu17_check_change();
    CREATE TRIGGER edu17_member AFTER UPDATE OF status,institution_id ON memberships
      FOR EACH ROW EXECUTE FUNCTION public.edu17_check_change();

    CREATE FUNCTION public.edu17_trace() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, pg_temp AS $$
    BEGIN
      IF TG_TABLE_NAME='membership_events' OR TG_OP='DELETE' THEN
        RAISE EXCEPTION 'PRESERVE_MEMBERSHIP_HISTORY' USING ERRCODE='23514';
      END IF;
      IF (OLD.id,OLD.institution_id,OLD.user_id) IS DISTINCT FROM
         (NEW.id,NEW.institution_id,NEW.user_id) THEN
        RAISE EXCEPTION 'MEMBERSHIP_IMMUTABLE' USING ERRCODE='23514';
      END IF;
      IF NEW.status IS DISTINCT FROM OLD.status THEN
        INSERT INTO public.membership_events(institution_id,membership_id,status,actor_user_id)
        VALUES (NEW.institution_id,NEW.id,NEW.status,
                NULLIF(current_setting('app.actor_user_id',true),'')::uuid);
        IF NEW.status='inactive' THEN
          UPDATE public.auth_sessions SET revoked_at=clock_timestamp()
            WHERE user_id=NEW.user_id AND active_institution_id=NEW.institution_id
              AND revoked_at IS NULL;
        END IF;
        NEW.updated_at=clock_timestamp();
      END IF;
      RETURN NEW;
    END $$;
    REVOKE ALL ON FUNCTION public.edu17_trace() FROM PUBLIC;
    CREATE TRIGGER edu17_trace_member BEFORE UPDATE OR DELETE ON memberships
      FOR EACH ROW EXECUTE FUNCTION public.edu17_trace();
    CREATE TRIGGER edu17_keep_history BEFORE UPDATE OR DELETE ON membership_events
      FOR EACH ROW EXECUTE FUNCTION public.edu17_trace();

    SELECT public.edu17_check_admin(id) FROM institutions ORDER BY id;
    """)


def downgrade() -> None:
    op.execute("""
    DROP VIEW institution_members;
    DROP TRIGGER edu17_keep_history ON membership_events;
    DROP TRIGGER edu17_trace_member ON memberships;
    DROP TRIGGER edu17_member ON memberships;
    DROP TRIGGER edu17_assignment ON membership_roles;
    DROP TRIGGER edu17_role ON roles;
    DROP TRIGGER edu17_account ON users;
    DROP FUNCTION public.edu17_trace();
    DROP FUNCTION public.edu17_check_change();
    DROP FUNCTION public.edu17_check_admin(uuid);
    """)
    op.drop_constraint(op.f("ck_users_email_format"), "users", type_="check")
    op.drop_table("membership_events")
    op.drop_table("institution_admin_guards")
