"""RLS that holds for the non-superuser runtime roles (plan 193 BUG-01, BUG-22)

Revision ID: 0016
Revises: 0014
Create Date: 2026-12-08

Policies read the tenant and principal through auth.current_*_id(), which return NULL for an unset
or empty setting instead of failing the cast. platform.extension_activation gets the tenant policy of
platform.extension_approval_event. dibaso_worker, where it exists, gets the grants of dibaso_app.
"""

from __future__ import annotations

from alembic import op

revision = "0016"
down_revision = "0014"
branch_labels = None
depends_on = None

_WORKFLOW_TABLES = (
    "biz_workflow_definition",
    "biz_workflow_run",
    "biz_task_instance",
    "biz_task_attempt",
    "biz_run_event",
)


def upgrade() -> None:
    for table in _WORKFLOW_TABLES:
        op.execute(
            f"ALTER POLICY {table}_tenant_isolation ON workflow.{table} "
            "USING (tenant_id = auth.current_tenant_id())"
        )
    op.execute(
        "ALTER POLICY user_settings_self_access ON platform.user_settings USING ("
        "tenant_id = auth.current_tenant_id() AND principal_id = auth.current_principal_id())"
    )
    op.execute("ALTER TABLE platform.extension_activation ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        DO $$ BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_policies
                WHERE schemaname = 'platform' AND tablename = 'extension_activation'
                  AND policyname = 'extension_activation_tenant_isolation'
            ) THEN
                CREATE POLICY extension_activation_tenant_isolation
                    ON platform.extension_activation
                    USING (tenant_id IS NULL OR tenant_id = auth.current_tenant_id());
            END IF;
        END $$;
        """
    )
    op.execute(
        """
        DO $$
        DECLARE s text;
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dibaso_worker') THEN
                FOR s IN SELECT nspname FROM pg_namespace
                         WHERE nspname IN ('auth','workflow','platform','audit','collab','core','mdm','ui')
                LOOP
                    EXECUTE format('GRANT USAGE ON SCHEMA %I TO dibaso_worker', s);
                    EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA %I TO dibaso_worker', s);
                    EXECUTE format('GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA %I TO dibaso_worker', s);
                    EXECUTE format('GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA %I TO dibaso_worker', s);
                    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO dibaso_worker', s);
                    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT USAGE, SELECT ON SEQUENCES TO dibaso_worker', s);
                    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I GRANT EXECUTE ON FUNCTIONS TO dibaso_worker', s);
                END LOOP;
            END IF;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP POLICY IF EXISTS extension_activation_tenant_isolation ON platform.extension_activation"
    )
    op.execute("ALTER TABLE platform.extension_activation DISABLE ROW LEVEL SECURITY")
    op.execute(
        "ALTER POLICY user_settings_self_access ON platform.user_settings USING ("
        "tenant_id = current_setting('app.tenant_id')::uuid "
        "AND principal_id = current_setting('app.principal_id')::uuid)"
    )
    for table in _WORKFLOW_TABLES:
        op.execute(
            f"ALTER POLICY {table}_tenant_isolation ON workflow.{table} "
            "USING (tenant_id = current_setting('app.tenant_id')::uuid)"
        )
