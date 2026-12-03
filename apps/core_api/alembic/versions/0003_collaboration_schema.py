"""collaboration schema

Revision ID: 0003
Revises: 0002
Create Date: 2026-03-26 00:00:00

Creates the full Collaboration Foundation data model:
  - platform.principal_party_link (identity bridge)
  - collab.group, group_membership, resource_link (context)
  - collab.thread, comment, annotation (content)
  - collab.notification_event, notification_inbox, notification_delivery_attempt (delivery)

All DDL is idempotent (IF NOT EXISTS / ADD COLUMN IF NOT EXISTS) so this
migration is safe to run on databases bootstrapped by initdb/01_base.sql.
"""

from __future__ import annotations

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── Schema ───────────────────────────────────────────────────────────
    op.execute("CREATE SCHEMA IF NOT EXISTS collab;")

    # ── 1. platform.principal_party_link ─────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS platform.principal_party_link (
        principal_id  uuid        PRIMARY KEY,
        party_id      uuid        NOT NULL,
        link_type     text        NOT NULL,
        login_allowed boolean     NOT NULL DEFAULT true,
        active_from   timestamptz NULL,
        active_to     timestamptz NULL,
        created_at    timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute("ALTER TABLE platform.principal_party_link ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'platform' AND tablename = 'principal_party_link'
              AND policyname = 'principal_party_link_self_access'
        ) THEN
            CREATE POLICY principal_party_link_self_access
              ON platform.principal_party_link
              USING (principal_id = auth.current_principal_id());
        END IF;
    END $$;
    """)

    # ── 2. collab.group ──────────────────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab."group" (
        group_id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id           uuid        NOT NULL,
        group_type          text        NOT NULL,
        name                text        NOT NULL,
        system_managed      boolean     NOT NULL DEFAULT false,
        context_entity_type text        NULL,
        context_entity_id   text        NULL,
        visibility_scope    text        NOT NULL DEFAULT 'GROUP_SHARED',
        created_by          uuid        NULL,
        created_at          timestamptz NOT NULL DEFAULT now(),
        updated_at          timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute('ALTER TABLE collab."group" ENABLE ROW LEVEL SECURITY;')
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'group'
              AND policyname = 'group_tenant_isolation'
        ) THEN
            CREATE POLICY group_tenant_isolation
              ON collab."group"
              USING (tenant_id = auth.current_tenant_id());
        END IF;
    END $$;
    """)

    # ── 3. collab.group_membership ───────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.group_membership (
        group_id      uuid        NOT NULL REFERENCES collab."group"(group_id),
        principal_id  uuid        NOT NULL,
        role_in_group text        NOT NULL DEFAULT 'member',
        active_from   timestamptz NULL,
        active_to     timestamptz NULL,
        created_at    timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (group_id, principal_id)
    );
    """)
    op.execute("ALTER TABLE collab.group_membership ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'group_membership'
              AND policyname = 'group_membership_tenant_isolation'
        ) THEN
            CREATE POLICY group_membership_tenant_isolation
              ON collab.group_membership
              USING (group_id IN (
                  SELECT g.group_id FROM collab."group" g
                  WHERE g.tenant_id = auth.current_tenant_id()
              ));
        END IF;
    END $$;
    """)

    # ── 4. collab.resource_link ──────────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.resource_link (
        resource_urn         text        NOT NULL,
        group_id             uuid        NOT NULL REFERENCES collab."group"(group_id),
        tenant_id            uuid        NOT NULL,
        resource_kind        text        NOT NULL,
        entity_type          text        NULL,
        entity_id            text        NULL,
        visibility_scope     text        NOT NULL,
        owner_principal_id   uuid        NULL,
        metadata_json        jsonb       NOT NULL DEFAULT '{}'::jsonb,
        created_at           timestamptz NOT NULL DEFAULT now(),
        updated_at           timestamptz NOT NULL DEFAULT now(),
        PRIMARY KEY (resource_urn, group_id),
        UNIQUE (resource_urn, tenant_id, group_id)
    );
    """)
    op.execute("ALTER TABLE collab.resource_link ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'resource_link'
              AND policyname = 'resource_link_tenant_isolation'
        ) THEN
            CREATE POLICY resource_link_tenant_isolation
              ON collab.resource_link
              USING (tenant_id = auth.current_tenant_id());
        END IF;
    END $$;
    """)

    # ── 5. collab.thread ─────────────────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.thread (
        thread_id        uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id        uuid        NOT NULL,
        resource_urn     text        NOT NULL,
        thread_kind      text        NOT NULL DEFAULT 'discussion',
        visibility_scope text        NOT NULL,
        group_id         uuid        NULL REFERENCES collab."group"(group_id),
        status           text        NOT NULL DEFAULT 'open',
        created_by       uuid        NULL,
        created_at       timestamptz NOT NULL DEFAULT now(),
        updated_at       timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_collab_thread_resource ON collab.thread (tenant_id, resource_urn);"
    )
    op.execute("ALTER TABLE collab.thread ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'thread'
              AND policyname = 'thread_tenant_isolation'
        ) THEN
            CREATE POLICY thread_tenant_isolation
              ON collab.thread
              USING (tenant_id = auth.current_tenant_id());
        END IF;
    END $$;
    """)

    # ── 6. collab.comment ────────────────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.comment (
        comment_id           uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        thread_id            uuid        NOT NULL REFERENCES collab.thread(thread_id),
        parent_comment_id    uuid        NULL REFERENCES collab.comment(comment_id),
        author_principal_id  uuid        NOT NULL,
        body_markdown        text        NOT NULL,
        mentions_json        jsonb       NOT NULL DEFAULT '[]'::jsonb,
        is_system_generated  boolean     NOT NULL DEFAULT false,
        edited_at            timestamptz NULL,
        created_at           timestamptz NOT NULL DEFAULT now(),
        updated_at           timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_collab_comment_thread ON collab.comment (thread_id, created_at);"
    )
    op.execute("ALTER TABLE collab.comment ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'comment'
              AND policyname = 'comment_tenant_isolation'
        ) THEN
            CREATE POLICY comment_tenant_isolation
              ON collab.comment
              USING (thread_id IN (
                  SELECT t.thread_id FROM collab.thread t
                  WHERE t.tenant_id = auth.current_tenant_id()
              ));
        END IF;
    END $$;
    """)

    # ── 7. collab.annotation ─────────────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.annotation (
        annotation_id        uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id            uuid        NOT NULL,
        resource_urn         text        NOT NULL,
        thread_id            uuid        NULL REFERENCES collab.thread(thread_id),
        author_principal_id  uuid        NOT NULL,
        body_markdown        text        NULL,
        target_selector_json jsonb       NOT NULL,
        selector_type        text        NOT NULL,
        state_json           jsonb       NULL,
        created_at           timestamptz NOT NULL DEFAULT now(),
        updated_at           timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_collab_annotation_resource ON collab.annotation (tenant_id, resource_urn);"
    )
    op.execute("ALTER TABLE collab.annotation ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'annotation'
              AND policyname = 'annotation_tenant_isolation'
        ) THEN
            CREATE POLICY annotation_tenant_isolation
              ON collab.annotation
              USING (tenant_id = auth.current_tenant_id());
        END IF;
    END $$;
    """)

    # ── 8. collab.notification_event ─────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.notification_event (
        event_id             uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id            uuid        NOT NULL,
        type                 text        NOT NULL,
        source               text        NOT NULL,
        subject              text        NULL,
        resource_urn         text        NULL,
        actor_principal_id   uuid        NULL,
        data_json            jsonb       NOT NULL DEFAULT '{}'::jsonb,
        time                 timestamptz NOT NULL DEFAULT now(),
        trace_id             text        NULL
    );
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_collab_notification_event_tenant ON collab.notification_event (tenant_id, time DESC);"
    )
    op.execute("ALTER TABLE collab.notification_event ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'notification_event'
              AND policyname = 'notification_event_tenant_isolation'
        ) THEN
            CREATE POLICY notification_event_tenant_isolation
              ON collab.notification_event
              USING (tenant_id = auth.current_tenant_id());
        END IF;
    END $$;
    """)

    # ── 9. collab.notification_inbox ─────────────────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.notification_inbox (
        inbox_id        uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id       uuid        NOT NULL,
        principal_id    uuid        NOT NULL,
        event_id        uuid        NOT NULL REFERENCES collab.notification_event(event_id),
        delivery_state  text        NOT NULL DEFAULT 'PENDING',
        read_at         timestamptz NULL,
        dismissed_at    timestamptz NULL,
        created_at      timestamptz NOT NULL DEFAULT now(),
        updated_at      timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_collab_notification_inbox_principal ON collab.notification_inbox (tenant_id, principal_id, delivery_state);"
    )
    op.execute("ALTER TABLE collab.notification_inbox ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'notification_inbox'
              AND policyname = 'notification_inbox_self_access'
        ) THEN
            CREATE POLICY notification_inbox_self_access
              ON collab.notification_inbox
              USING (
                  tenant_id = auth.current_tenant_id()
                  AND principal_id = auth.current_principal_id()
              );
        END IF;
    END $$;
    """)

    # ── 10. collab.notification_delivery_attempt ─────────────────────────
    op.execute("""
    CREATE TABLE IF NOT EXISTS collab.notification_delivery_attempt (
        delivery_attempt_id  uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        inbox_id             uuid        NOT NULL REFERENCES collab.notification_inbox(inbox_id),
        channel              text        NOT NULL,
        status               text        NOT NULL,
        provider_response_json jsonb     NOT NULL DEFAULT '{}'::jsonb,
        created_at           timestamptz NOT NULL DEFAULT now()
    );
    """)
    op.execute("ALTER TABLE collab.notification_delivery_attempt ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'collab' AND tablename = 'notification_delivery_attempt'
              AND policyname = 'notification_delivery_attempt_tenant_isolation'
        ) THEN
            CREATE POLICY notification_delivery_attempt_tenant_isolation
              ON collab.notification_delivery_attempt
              USING (inbox_id IN (
                  SELECT i.inbox_id FROM collab.notification_inbox i
                  WHERE i.tenant_id = auth.current_tenant_id()
              ));
        END IF;
    END $$;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS collab.notification_delivery_attempt;")
    op.execute("DROP TABLE IF EXISTS collab.notification_inbox;")
    op.execute("DROP TABLE IF EXISTS collab.notification_event;")
    op.execute("DROP TABLE IF EXISTS collab.annotation;")
    op.execute("DROP TABLE IF EXISTS collab.comment;")
    op.execute("DROP TABLE IF EXISTS collab.thread;")
    op.execute("DROP TABLE IF EXISTS collab.resource_link;")
    op.execute("DROP TABLE IF EXISTS collab.group_membership;")
    op.execute('DROP TABLE IF EXISTS collab."group";')
    op.execute("DROP TABLE IF EXISTS platform.principal_party_link;")
