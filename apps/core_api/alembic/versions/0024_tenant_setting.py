"""platform.tenant_setting: one JSON value per tenant and key, changed by tenant admins (plan 200 P4)

Revision ID: 0024
Revises: 0023
Create Date: 2026-12-09

Tenant RLS; dibaso_app and dibaso_worker hold DML through the platform default privileges of initdb.
"""

from alembic import op

revision = "0024"
down_revision = "0023"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS platform.tenant_setting (
            tenant_id uuid NOT NULL,
            key text NOT NULL,
            value jsonb NOT NULL,
            updated_by text NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY (tenant_id, key)
        )
        """
    )
    op.execute("ALTER TABLE platform.tenant_setting ENABLE ROW LEVEL SECURITY")
    op.execute("DROP POLICY IF EXISTS tenant_setting_tenant_isolation ON platform.tenant_setting")
    op.execute(
        "CREATE POLICY tenant_setting_tenant_isolation ON platform.tenant_setting "
        "USING (tenant_id = auth.current_tenant_id())"
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS platform.tenant_setting")
