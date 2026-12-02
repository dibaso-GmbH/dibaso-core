"""native workflow engine hardening

Revision ID: 0008
Revises: 0007
Create Date: 2026-05-28 00:00:00

Adds columns and indexes required by the staged native-first execution plan
in ``_devel/130_native_vs_temporal.yaml``:

  * ``biz_workflow_run.runtime`` (native | temporal) — engine attribution.
  * ``biz_workflow_run.interpreter_version`` — pinned at run start (N9).
  * ``biz_workflow_run.cancellation_requested_at`` and
    ``cancellation_requested_by`` — first-class cancel state (N5).
  * ``biz_task_instance.cancel_requested`` — per-task drain flag (N5).
  * ``biz_task_attempt.last_heartbeat_at`` and ``heartbeat_timeout_seconds``
    — activity heartbeats (N6).
  * ``biz_run_event.event_key`` + unique idempotency index
    (``(tenant_id, run_id, event_key) WHERE event_key IS NOT NULL``) (N0/N9).
  * ``biz_run_event.source_engine`` (native | temporal) for visibility (N0).
  * Visibility index on
    ``biz_workflow_run (tenant_id, runtime, status, started_at DESC)`` (N6).

The migration is additive and reversible. Existing rows default to
``runtime='native'`` and ``source_engine='native'`` so no behavioral change
for in-flight runs.
"""

from __future__ import annotations

from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── biz_workflow_run ─────────────────────────────────────────────────
    op.execute("""
    ALTER TABLE workflow.biz_workflow_run
        ADD COLUMN IF NOT EXISTS runtime text NOT NULL DEFAULT 'native',
        ADD COLUMN IF NOT EXISTS interpreter_version text NOT NULL DEFAULT '1',
        ADD COLUMN IF NOT EXISTS cancellation_requested_at timestamptz,
        ADD COLUMN IF NOT EXISTS cancellation_requested_by text;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_workflow_run
        DROP CONSTRAINT IF EXISTS biz_workflow_run_runtime_check;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_workflow_run
        ADD CONSTRAINT biz_workflow_run_runtime_check
        CHECK (runtime IN ('native', 'temporal'));
    """)
    # Visibility index — Temporal-style "search attributes" mirrored as
    # indexed columns so hot list views never JSONB-scan.
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_run_visibility
        ON workflow.biz_workflow_run (tenant_id, runtime, status, started_at DESC);
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_run_primary_resource
        ON workflow.biz_workflow_run (tenant_id, primary_resource_urn)
        WHERE primary_resource_urn IS NOT NULL;
    """)

    # ── biz_task_instance ────────────────────────────────────────────────
    op.execute("""
    ALTER TABLE workflow.biz_task_instance
        ADD COLUMN IF NOT EXISTS cancel_requested boolean NOT NULL DEFAULT false;
    """)

    # ── biz_task_attempt — activity heartbeats ───────────────────────────
    op.execute("""
    ALTER TABLE workflow.biz_task_attempt
        ADD COLUMN IF NOT EXISTS last_heartbeat_at timestamptz,
        ADD COLUMN IF NOT EXISTS heartbeat_timeout_seconds int;
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_task_attempt_heartbeat
        ON workflow.biz_task_attempt (tenant_id, status, last_heartbeat_at)
        WHERE status = 'RUNNING' AND last_heartbeat_at IS NOT NULL;
    """)

    # ── biz_run_event — idempotency + source_engine ──────────────────────
    op.execute("""
    ALTER TABLE workflow.biz_run_event
        ADD COLUMN IF NOT EXISTS event_key text,
        ADD COLUMN IF NOT EXISTS source_engine text NOT NULL DEFAULT 'native',
        ADD COLUMN IF NOT EXISTS node_key text,
        ADD COLUMN IF NOT EXISTS attempt_no int;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_run_event
        DROP CONSTRAINT IF EXISTS biz_run_event_source_engine_check;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_run_event
        ADD CONSTRAINT biz_run_event_source_engine_check
        CHECK (source_engine IN ('native', 'temporal'));
    """)
    op.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS uq_biz_run_event_event_key
        ON workflow.biz_run_event (tenant_id, run_id, event_key)
        WHERE event_key IS NOT NULL;
    """)


def downgrade() -> None:
    # biz_run_event
    op.execute("DROP INDEX IF EXISTS workflow.uq_biz_run_event_event_key;")
    op.execute("""
    ALTER TABLE workflow.biz_run_event
        DROP CONSTRAINT IF EXISTS biz_run_event_source_engine_check;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_run_event
        DROP COLUMN IF EXISTS attempt_no,
        DROP COLUMN IF EXISTS node_key,
        DROP COLUMN IF EXISTS source_engine,
        DROP COLUMN IF EXISTS event_key;
    """)

    # biz_task_attempt
    op.execute("DROP INDEX IF EXISTS workflow.idx_biz_task_attempt_heartbeat;")
    op.execute("""
    ALTER TABLE workflow.biz_task_attempt
        DROP COLUMN IF EXISTS heartbeat_timeout_seconds,
        DROP COLUMN IF EXISTS last_heartbeat_at;
    """)

    # biz_task_instance
    op.execute("""
    ALTER TABLE workflow.biz_task_instance
        DROP COLUMN IF EXISTS cancel_requested;
    """)

    # biz_workflow_run
    op.execute("DROP INDEX IF EXISTS workflow.idx_biz_wf_run_primary_resource;")
    op.execute("DROP INDEX IF EXISTS workflow.idx_biz_wf_run_visibility;")
    op.execute("""
    ALTER TABLE workflow.biz_workflow_run
        DROP CONSTRAINT IF EXISTS biz_workflow_run_runtime_check;
    """)
    op.execute("""
    ALTER TABLE workflow.biz_workflow_run
        DROP COLUMN IF EXISTS cancellation_requested_by,
        DROP COLUMN IF EXISTS cancellation_requested_at,
        DROP COLUMN IF EXISTS interpreter_version,
        DROP COLUMN IF EXISTS runtime;
    """)
