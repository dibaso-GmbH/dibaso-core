"""user settings

Revision ID: 0005
Revises: 0004
Create Date: 2026-03-26 00:00:00

Creates platform.user_settings for per-user application preferences and
account-management request state.
"""

from __future__ import annotations

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
    CREATE TABLE IF NOT EXISTS platform.user_settings (
        tenant_id                        uuid        NOT NULL,
        principal_id                     uuid        NOT NULL,
        locale_code                      text        NOT NULL DEFAULT 'en-US',
        timezone                         text        NOT NULL DEFAULT 'UTC',
        ui_density                       text        NOT NULL DEFAULT 'comfortable',
        notification_prefs_json          jsonb       NOT NULL DEFAULT '{}'::jsonb,
        pending_email                    text        NULL,
        email_change_requested_at        timestamptz NULL,
        password_reset_requested_at      timestamptz NULL,
        created_at                       timestamptz NOT NULL DEFAULT now(),
        updated_at                       timestamptz NOT NULL DEFAULT now(),
        updated_by                       uuid        NULL,
        PRIMARY KEY (tenant_id, principal_id)
    );
    """)

    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_user_settings_updated_at
      ON platform.user_settings (tenant_id, updated_at DESC);
    """)

    op.execute("ALTER TABLE platform.user_settings ENABLE ROW LEVEL SECURITY;")
    op.execute("""
    DO $$ BEGIN
        IF NOT EXISTS (
            SELECT 1 FROM pg_policies
            WHERE schemaname = 'platform' AND tablename = 'user_settings'
              AND policyname = 'user_settings_self_access'
        ) THEN
            CREATE POLICY user_settings_self_access
              ON platform.user_settings
              USING (
                tenant_id = current_setting('app.tenant_id')::uuid
                AND principal_id = current_setting('app.principal_id')::uuid
              );
        END IF;
    END $$;
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS platform.user_settings CASCADE;")
