"""omnibar command log

Revision ID: 0006
Revises: 0005
Create Date: 2026-04-27 00:00:00

Creates ui.omnibar_command_log for capturing every omnibar interaction.
The table is designed for millions of rows per tenant — uses BRIN on
created_at (append-only), B-tree on (tenant_id, principal_id, created_at DESC)
for per-user history queries, and a partial index for the UI-visible subset.
"""

from __future__ import annotations

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE IF NOT EXISTS ui.omnibar_command_log (
        log_id              uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        tenant_id           uuid        NOT NULL,
        principal_id        uuid        NOT NULL,
        principal_name      text        NULL,
        created_at          timestamptz NOT NULL DEFAULT now(),
        original_query      text        NOT NULL,
        refined_query       text        NULL,
        query_parameters    jsonb       NOT NULL DEFAULT '{}'::jsonb,
        query_response_references jsonb NOT NULL DEFAULT '[]'::jsonb,
        visible_in_ui       boolean     NOT NULL DEFAULT true
    );
    """)

    # ── Indexes (optimised for millions of rows) ─────────────────────────
    # Per-user history (the hot path): tenant + principal + recent-first.
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_omnibar_log_user_history
      ON ui.omnibar_command_log (tenant_id, principal_id, created_at DESC);
    """)

    # BRIN on the append-only created_at — tiny on disk, great for
    # range-scan analytics over the whole log.
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_omnibar_log_created_brin
      ON ui.omnibar_command_log USING BRIN (created_at);
    """)

    # Partial index: only the rows the UI will ever fetch (visible=true).
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_omnibar_log_visible
      ON ui.omnibar_command_log (tenant_id, principal_id, created_at DESC)
      WHERE visible_in_ui = true;
    """)

    # ── RLS ──────────────────────────────────────────────────────────────
    op.execute("ALTER TABLE ui.omnibar_command_log ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'ui' AND tablename = 'omnibar_command_log'
              AND policyname = 'omnibar_command_log_self_access'
        ) THEN
            CREATE POLICY omnibar_command_log_self_access
              ON ui.omnibar_command_log
              USING (
                  tenant_id = auth.current_tenant_id()
                  AND principal_id = auth.current_principal_id()
              )
              WITH CHECK (
                  tenant_id = auth.current_tenant_id()
                  AND principal_id = auth.current_principal_id()
              );
        END IF;
    END $$;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS ui.omnibar_command_log;")
