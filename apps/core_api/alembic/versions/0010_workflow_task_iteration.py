"""workflow task loop iteration column (plan 170 A0 / FIT-GAP-07)

Revision ID: 0010
Revises: 0009
Create Date: 2026-05-29

Loops route the same task node back multiple times. The original
``UNIQUE (tenant_id, run_id, node_key, attempt)`` constraint forced every
re-entry to collide on the default ``attempt = 0`` row, crashing cyclic
workflows (robot pick loops, retry-with-state agents). This migration adds an
``iteration`` column (the loop index, default 0) and replaces the unique
constraint with ``UNIQUE (tenant_id, run_id, node_key, iteration)``. Per-attempt
retries continue to update the ``attempt`` counter in-place on the same row.
"""

from __future__ import annotations

from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add the loop iteration column (idempotent).
    op.execute(
        """
        ALTER TABLE workflow.biz_task_instance
            ADD COLUMN IF NOT EXISTS iteration int NOT NULL DEFAULT 0;
        """
    )

    # 2. Drop the old (..., attempt) unique constraint regardless of its
    #    auto-generated name, then add the (..., iteration) unique constraint.
    op.execute(
        """
        DO $$
        DECLARE
            con_name text;
        BEGIN
            SELECT c.conname INTO con_name
            FROM pg_constraint c
            JOIN pg_class t ON t.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = t.relnamespace
            WHERE n.nspname = 'workflow'
              AND t.relname = 'biz_task_instance'
              AND c.contype = 'u'
              AND pg_get_constraintdef(c.oid) ILIKE '%node_key, attempt%';
            IF con_name IS NOT NULL THEN
                EXECUTE format(
                    'ALTER TABLE workflow.biz_task_instance DROP CONSTRAINT %I',
                    con_name
                );
            END IF;
        END $$;
        """
    )
    op.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS uq_biz_task_instance_node_iteration
            ON workflow.biz_task_instance (tenant_id, run_id, node_key, iteration);
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP INDEX IF EXISTS workflow.uq_biz_task_instance_node_iteration;"
    )
    # Restore the original (..., attempt) unique constraint.
    op.execute(
        """
        ALTER TABLE workflow.biz_task_instance
            ADD CONSTRAINT biz_task_instance_tenant_id_run_id_node_key_attempt_key
            UNIQUE (tenant_id, run_id, node_key, attempt);
        """
    )
    op.execute(
        """
        ALTER TABLE workflow.biz_task_instance
            DROP COLUMN IF EXISTS iteration;
        """
    )
