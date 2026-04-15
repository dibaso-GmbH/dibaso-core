"""Scheduler primitives — DB-aware but service-agnostic.

Handles task claiming via SELECT FOR UPDATE SKIP LOCKED, attempt tracking,
task completion/failure, timeout sweeps, and run event emission.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.runtime import compute_retry_at
from dibaso_workflows.contracts.dsl import RetryPolicy


async def claim_ready_tasks(
    pool: Any,
    ctx: SecurityContext,
    limit: int = 10,
) -> list[dict]:
    """Claim tasks that are QUEUED or in RETRY_WAIT with retry_at <= now().

    Uses SELECT FOR UPDATE SKIP LOCKED so parallel workers do not clash.
    """
    sql = """
    SELECT task_id, run_id, node_key, status, actor_kind, assignee_kind,
           assignee_ref, attempt, max_attempts, retry_policy_json,
           timeout_seconds, input_json, tenant_id
    FROM workflow.biz_task_instance
    WHERE status IN ('QUEUED', 'RETRY_WAIT')
      AND (retry_at IS NULL OR retry_at <= now())
    ORDER BY priority DESC, created_at ASC
    LIMIT $1
    FOR UPDATE SKIP LOCKED
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, limit)
    return [dict(r) for r in rows]


async def start_task_attempt(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    tenant_id: uuid.UUID,
    executor_id: str | None = None,
    trace_id: str | None = None,
) -> dict:
    """Increment attempt count and create a biz_task_attempt row."""
    now = datetime.now(timezone.utc)

    # Update task to RUNNING
    sql_update = """
    UPDATE workflow.biz_task_instance
    SET status = 'RUNNING',
        attempt = attempt + 1,
        started_at = COALESCE(started_at, $2),
        timeout_at = CASE
            WHEN timeout_seconds IS NOT NULL
            THEN $2 + make_interval(secs => timeout_seconds)
            ELSE NULL
        END
    WHERE task_id = $1
    RETURNING attempt
    """
    sql_insert = """
    INSERT INTO workflow.biz_task_attempt
        (tenant_id, task_id, attempt_no, started_at, executor_id, trace_id, status)
    VALUES ($1, $2, $3, $4, $5, $6, 'RUNNING')
    RETURNING attempt_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql_update, task_id, now)
        attempt_no = row["attempt"]
        attempt_row = await conn.fetchrow(
            sql_insert, tenant_id, task_id, attempt_no, now, executor_id, trace_id,
        )
    return {"attempt_id": attempt_row["attempt_id"], "attempt_no": attempt_no}


async def complete_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    output_json: dict | None = None,
) -> None:
    """Mark a task as COMPLETED."""
    now = datetime.now(timezone.utc)
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'COMPLETED', ended_at = $2, output_json = $3
    WHERE task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, task_id, now, output_json)

    # Also close the latest attempt
    sql_attempt = """
    UPDATE workflow.biz_task_attempt
    SET status = 'COMPLETED', ended_at = $2
    WHERE task_id = $1 AND ended_at IS NULL
    ORDER BY attempt_no DESC LIMIT 1
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_attempt, task_id, now)


async def fail_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    error: str,
    error_json: dict | None = None,
) -> TaskStatus:
    """Fail a task. If retries remain, set RETRY_WAIT; otherwise FAILED.

    Returns the new task status.
    """
    now = datetime.now(timezone.utc)

    # Read current state
    sql_read = """
    SELECT attempt, max_attempts, retry_policy_json
    FROM workflow.biz_task_instance
    WHERE task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql_read, task_id)

    attempt = row["attempt"]
    max_attempts = row["max_attempts"]
    retry_policy_json = row["retry_policy_json"]

    if attempt < max_attempts and retry_policy_json:
        policy = RetryPolicy(**retry_policy_json)
        retry_at = compute_retry_at(policy, attempt)
        new_status = TaskStatus.RETRY_WAIT
        sql_update = """
        UPDATE workflow.biz_task_instance
        SET status = 'RETRY_WAIT', retry_at = $2, last_error = $3, last_error_json = $4
        WHERE task_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(sql_update, task_id, retry_at, error, error_json)
    else:
        new_status = TaskStatus.FAILED
        sql_update = """
        UPDATE workflow.biz_task_instance
        SET status = 'FAILED', ended_at = $2, last_error = $3, last_error_json = $4
        WHERE task_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(sql_update, task_id, now, error, error_json)

    # Close the latest attempt
    sql_attempt = """
    UPDATE workflow.biz_task_attempt
    SET status = $2, ended_at = $3
    WHERE task_id = $1 AND ended_at IS NULL
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_attempt, task_id, str(new_status), now)

    return new_status


async def timeout_tasks(
    pool: Any,
    ctx: SecurityContext,
) -> list[uuid.UUID]:
    """Find and mark RUNNING tasks with timeout_at <= now() as TIMED_OUT."""
    now = datetime.now(timezone.utc)
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'TIMED_OUT', ended_at = $1
    WHERE status = 'RUNNING' AND timeout_at IS NOT NULL AND timeout_at <= $1
    RETURNING task_id
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, now)
    return [row["task_id"] for row in rows]


async def emit_run_event(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    event_type: str,
    task_id: uuid.UUID | None = None,
    from_status: str | None = None,
    to_status: str | None = None,
    actor: str | None = None,
    data_json: dict | None = None,
    trace_id: str | None = None,
) -> uuid.UUID:
    """Append an event to biz_run_event (append-only)."""
    sql = """
    INSERT INTO workflow.biz_run_event
        (tenant_id, run_id, task_id, event_type, from_status, to_status,
         actor, data_json, trace_id)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
    RETURNING event_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql, tenant_id, run_id, task_id, event_type,
            from_status, to_status, actor, data_json, trace_id,
        )
    return row["event_id"]
