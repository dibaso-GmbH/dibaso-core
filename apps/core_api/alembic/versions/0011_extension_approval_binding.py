"""extension approval binding + append-only approval event log (plan 170 B1)

Revision ID: 0011
Revises: 0010
Create Date: 2026-05-29

Binds ``platform.extension_activation`` to the workflow run that governs its
approval (``workflow_run_id``) and adds the append-only
``platform.extension_approval_event`` ledger. The ledger records every gate
outcome and human decision for an activation. It is APPEND-ONLY — like
``audit.event_log`` and ``collab.notification_event``, rows are never updated
or deleted; PK-rename paths skip it (see ``APPEND_ONLY_TABLES``).
"""

from __future__ import annotations

from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE platform.extension_activation
            ADD COLUMN IF NOT EXISTS workflow_run_id uuid NULL;
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_extension_activation_workflow_run
            ON platform.extension_activation (workflow_run_id)
            WHERE workflow_run_id IS NOT NULL;
        """
    )

    # APPEND-ONLY ledger. INSERT-only; never UPDATE/DELETE.
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS platform.extension_approval_event (
            event_id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            activation_id       uuid NOT NULL,
            workflow_run_id     uuid NULL,
            tenant_id           uuid NULL,
            capsule_digest      text NULL,
            decision            text NOT NULL,
            gate                text NOT NULL,
            actor_principal_id  uuid NULL,
            reason              text NULL,
            evidence_ref        text NULL,
            data_json           jsonb NOT NULL DEFAULT '{}'::jsonb,
            created_at          timestamptz NOT NULL DEFAULT now()
        );
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_extension_approval_event_activation
            ON platform.extension_approval_event (activation_id, created_at);
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_extension_approval_event_run
            ON platform.extension_approval_event (workflow_run_id)
            WHERE workflow_run_id IS NOT NULL;
        """
    )

    # RLS: enable (not force) so the table owner bypasses and dibaso_app is
    # tenant-scoped, consistent with the other platform tables.
    op.execute("ALTER TABLE platform.extension_approval_event ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_policies
                WHERE schemaname='platform'
                  AND tablename='extension_approval_event'
                  AND policyname='extension_approval_event_tenant_isolation'
            ) THEN
                CREATE POLICY extension_approval_event_tenant_isolation
                    ON platform.extension_approval_event
                    USING (
                        tenant_id IS NULL
                        OR tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
                    );
            END IF;
        END $$;
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS platform.extension_approval_event")
    op.execute("DROP INDEX IF EXISTS platform.idx_extension_activation_workflow_run")
    op.execute(
        "ALTER TABLE platform.extension_activation DROP COLUMN IF EXISTS workflow_run_id"
    )
