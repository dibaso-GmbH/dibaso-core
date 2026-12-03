"""business workflow schema

Revision ID: 0004
Revises: 0003
Create Date: 2026-03-26 00:00:00

Drops legacy workflow tables (checkpoint, hitl_request, report_job) and creates
the business workflow data model:
  - workflow.biz_workflow_definition (INSERT-ONLY with immutability trigger)
  - workflow.biz_workflow_run
  - workflow.biz_task_instance
  - workflow.biz_task_attempt (append-only)
  - workflow.biz_run_event (append-only)

All tables enforce RLS via tenant_id = current_setting('app.tenant_id')::uuid.
"""

from __future__ import annotations

from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── Step A: DROP legacy tables ───────────────────────────────────────
    op.execute("DROP TABLE IF EXISTS workflow.report_job CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.hitl_request CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.checkpoint CASCADE;")

    # ── Step B: CREATE new tables ────────────────────────────────────────

    # 1. workflow.biz_workflow_definition
    op.execute("""
    CREATE TABLE IF NOT EXISTS workflow.biz_workflow_definition (
        tenant_id              uuid        NOT NULL,
        workflow_id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        slug                   text        NOT NULL,
        version                text        NOT NULL,
        version_ordinal        int         NOT NULL,
        enabled                boolean     NOT NULL DEFAULT true,
        schedule_json          jsonb,
        definition_yaml        text        NOT NULL,
        definition_hash        text        NOT NULL,
        source_kind            text        NOT NULL,
        source_ref             text,
        effective_snapshot_id  uuid,
        created_at             timestamptz NOT NULL DEFAULT now(),
        created_by             text        NOT NULL,
        UNIQUE (tenant_id, slug, version)
    );
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_def_slug
        ON workflow.biz_workflow_definition (tenant_id, slug, enabled);
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_def_snapshot
        ON workflow.biz_workflow_definition (tenant_id, effective_snapshot_id);
    """)

    # 2. workflow.biz_workflow_run
    op.execute("""
    CREATE TABLE IF NOT EXISTS workflow.biz_workflow_run (
        tenant_id              uuid        NOT NULL,
        run_id                 uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        workflow_id            uuid        NOT NULL
            REFERENCES workflow.biz_workflow_definition(workflow_id),
        slug                   text        NOT NULL,
        version                text        NOT NULL,
        status                 text        NOT NULL,
        started_at             timestamptz,
        ended_at               timestamptz,
        next_tick_at           timestamptz,
        trigger_kind           text        NOT NULL,
        trigger_ref            text,
        input_json             jsonb,
        context_json           jsonb       NOT NULL DEFAULT '{}'::jsonb,
        output_json            jsonb,
        idempotency_key        text,
        collab_thread_id       uuid,
        primary_resource_urn   text,
        run_revision           int         NOT NULL DEFAULT 1,
        last_heartbeat_at      timestamptz,
        created_at             timestamptz NOT NULL DEFAULT now(),
        created_by             text        NOT NULL
    );
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_run_status
        ON workflow.biz_workflow_run (tenant_id, status, next_tick_at);
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_wf_run_slug
        ON workflow.biz_workflow_run (tenant_id, slug, started_at DESC);
    """)

    # 3. workflow.biz_task_instance
    op.execute("""
    CREATE TABLE IF NOT EXISTS workflow.biz_task_instance (
        tenant_id              uuid        NOT NULL,
        task_id                uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        run_id                 uuid        NOT NULL
            REFERENCES workflow.biz_workflow_run(run_id),
        node_key               text        NOT NULL,
        status                 text        NOT NULL,
        actor_kind             text        NOT NULL,
        assignee_kind          text,
        assignee_ref           text,
        priority               int         NOT NULL DEFAULT 0,
        attempt                int         NOT NULL DEFAULT 0,
        max_attempts           int         NOT NULL DEFAULT 3,
        retry_policy_json      jsonb,
        timeout_seconds        int,
        timeout_at             timestamptz,
        retry_at               timestamptz,
        started_at             timestamptz,
        ended_at               timestamptz,
        last_error             text,
        last_error_json        jsonb,
        input_json             jsonb,
        output_json            jsonb,
        collab_thread_id       uuid,
        created_at             timestamptz NOT NULL DEFAULT now(),
        created_by             text        NOT NULL,
        UNIQUE (tenant_id, run_id, node_key, attempt)
    );
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_task_status
        ON workflow.biz_task_instance (tenant_id, status, retry_at);
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_task_run
        ON workflow.biz_task_instance (tenant_id, run_id);
    """)

    # 4. workflow.biz_task_attempt (append-only)
    op.execute("""
    CREATE TABLE IF NOT EXISTS workflow.biz_task_attempt (
        tenant_id              uuid        NOT NULL,
        attempt_id             uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        task_id                uuid        NOT NULL
            REFERENCES workflow.biz_task_instance(task_id),
        attempt_no             int         NOT NULL,
        started_at             timestamptz NOT NULL DEFAULT now(),
        ended_at               timestamptz,
        executor_id            text,
        trace_id               text,
        span_id                text,
        status                 text        NOT NULL,
        log_json               jsonb,
        evidence_ref           text,
        UNIQUE (tenant_id, task_id, attempt_no)
    );
    """)

    # 5. workflow.biz_run_event (append-only)
    op.execute("""
    CREATE TABLE IF NOT EXISTS workflow.biz_run_event (
        tenant_id              uuid        NOT NULL,
        event_id               uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
        run_id                 uuid        NOT NULL
            REFERENCES workflow.biz_workflow_run(run_id),
        task_id                uuid,
        event_type             text        NOT NULL,
        from_status            text,
        to_status              text,
        actor                  text,
        data_json              jsonb,
        created_at             timestamptz NOT NULL DEFAULT now(),
        trace_id               text
    );
    """)
    op.execute("""
    CREATE INDEX IF NOT EXISTS idx_biz_run_event_run
        ON workflow.biz_run_event (tenant_id, run_id, created_at);
    """)

    # ── Step C: Immutability trigger on biz_workflow_definition ───────────
    op.execute("""
    CREATE OR REPLACE FUNCTION workflow.reject_definition_update()
    RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF OLD.definition_yaml IS DISTINCT FROM NEW.definition_yaml
           OR OLD.definition_hash IS DISTINCT FROM NEW.definition_hash THEN
            RAISE EXCEPTION 'workflow definitions are immutable: definition_yaml and definition_hash cannot be updated';
        END IF;
        RETURN NEW;
    END;
    $$;
    """)
    op.execute("""
    CREATE TRIGGER enforce_definition_immutability
        BEFORE UPDATE ON workflow.biz_workflow_definition
        FOR EACH ROW EXECUTE FUNCTION workflow.reject_definition_update();
    """)

    # ── Step D: RLS on all 5 biz_* tables ────────────────────────────────
    for table in (
        "biz_workflow_definition",
        "biz_workflow_run",
        "biz_task_instance",
        "biz_task_attempt",
        "biz_run_event",
    ):
        fqn = f"workflow.{table}"
        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- table names from the literal tuple above
        op.execute(f"ALTER TABLE {fqn} ENABLE ROW LEVEL SECURITY;")
        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- table names from the literal tuple above
        op.execute(f"""
        DO $$ BEGIN
            IF NOT EXISTS (
                SELECT 1 FROM pg_policies
                WHERE schemaname = 'workflow' AND tablename = '{table}'
                  AND policyname = '{table}_tenant_isolation'
            ) THEN
                CREATE POLICY {table}_tenant_isolation
                  ON {fqn}
                  USING (tenant_id = current_setting('app.tenant_id')::uuid);
            END IF;
        END $$;
        """)  # noqa: S608 -- table names from the literal tuple above


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS workflow.biz_run_event CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.biz_task_attempt CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.biz_task_instance CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.biz_workflow_run CASCADE;")
    op.execute("DROP TABLE IF EXISTS workflow.biz_workflow_definition CASCADE;")
    op.execute("DROP FUNCTION IF EXISTS workflow.reject_definition_update() CASCADE;")
    # Legacy tables are NOT recreated (data was disposable per plan)
