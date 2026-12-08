"""Reusable workflow run launcher (boundary code).

Provides a single ``start_workflow_run`` entry point so that *every* caller —
the HTTP API, the MCP tool, and internal services such as extension
activation — creates runs through one uniform, auditable code path. This is
boundary code (DB + clock allowed); it is NOT part of the deterministic zone.

The launcher does NOT create collab threads — that integration is owned by the
HTTP layer and layered on top of the returned ``run_id`` when desired.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.contracts.statuses import SourceKind
from dibaso_workflows.scheduler import emit_run_event


@dataclass(frozen=True)
class StartedRun:
    """Outcome of a run-start request."""

    run_id: uuid.UUID
    workflow_id: uuid.UUID
    slug: str
    version: str
    status: str
    reused: bool


@log_call("start_workflow_run")
async def start_workflow_run(
    pool: Any,
    ctx: SecurityContext,
    *,
    slug: str,
    input_json: dict[str, Any] | None = None,
    trigger_kind: str = "API",
    idempotency_key: str | None = None,
    primary_resource_urn: str | None = None,
    created_by: str | None = None,
    platform: bool = False,
) -> StartedRun:
    """Start the latest enabled definition for ``slug``; PLATFORM definitions only when ``platform``.

    Resolves the definition, honours ``idempotency_key`` (returning the
    existing run when present), compiles the YAML, inserts the run row and the
    root task in the canonical envelope shape, and emits ``RUN_STARTED``.
    """
    created_by = created_by or str(ctx.principal_id or ctx.subject)

    sql_def = """
    SELECT workflow_id, slug, version, definition_yaml
    FROM workflow.biz_workflow_definition
    WHERE slug = $1 AND tenant_id = $2 AND enabled = true AND (source_kind = $3) = $4
    ORDER BY version_ordinal DESC LIMIT 1
    """
    async with rls_connection(pool, ctx) as conn:
        def_row = await conn.fetchrow(sql_def, slug, ctx.tenant_id, SourceKind.PLATFORM, platform)
    if not def_row:
        raise AppError("WF_DEFINITION_NOT_FOUND", meta={"slug": slug})

    if idempotency_key:
        sql_existing = """
        SELECT run_id, workflow_id, slug, version, status
        FROM workflow.biz_workflow_run
        WHERE workflow_id = $1 AND idempotency_key = $2
        """
        async with rls_connection(pool, ctx) as conn:
            existing = await conn.fetchrow(sql_existing, def_row["workflow_id"], idempotency_key)
        if existing:
            return StartedRun(
                run_id=existing["run_id"],
                workflow_id=existing["workflow_id"],
                slug=existing["slug"],
                version=existing["version"],
                status=existing["status"],
                reused=True,
            )

    compiled = compile_workflow(def_row["definition_yaml"])
    now = datetime.now(UTC)

    sql_run = """
    INSERT INTO workflow.biz_workflow_run
        (tenant_id, workflow_id, slug, version, status, started_at,
         trigger_kind, input_json, idempotency_key, primary_resource_urn, created_by)
    VALUES ($1, $2, $3, $4, 'QUEUED', $5, $6, $7, $8, $9, $10)
    RETURNING run_id
    """
    async with rls_connection(pool, ctx) as conn:
        run_row = await conn.fetchrow(
            sql_run,
            ctx.tenant_id,
            def_row["workflow_id"],
            def_row["slug"],
            def_row["version"],
            now,
            trigger_kind,
            json.dumps(input_json) if input_json else None,
            idempotency_key,
            primary_resource_urn,
            created_by,
        )
    run_id = run_row["run_id"]

    root_node = compiled.nodes[compiled.start_node_key]
    actor_kind = getattr(root_node, "actor_kind", "SYSTEM")
    assignee_kind = getattr(root_node, "assignee_kind", None)
    assignee_ref = getattr(root_node, "assignee_ref", None)
    input_mapping = getattr(root_node, "input_mapping", None)
    task_kind = getattr(root_node, "task_kind", "system_step")

    root_input_json = build_task_input_envelope(
        task_kind=task_kind,
        mapping=dict(input_mapping) if input_mapping else {},
        run_input=input_json or {},
        upstream={},
    )

    sql_task = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, status, actor_kind, assignee_kind,
         assignee_ref, input_json, created_by)
    VALUES ($1, $2, $3, 'QUEUED', $4, $5, $6, $7, $8)
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            sql_task,
            ctx.tenant_id,
            run_id,
            compiled.start_node_key,
            actor_kind,
            assignee_kind,
            assignee_ref,
            json.dumps(root_input_json),
            created_by,
        )

    await emit_run_event(
        pool,
        ctx,
        tenant_id=ctx.tenant_id,
        run_id=run_id,
        event_type="RUN_STARTED",
        to_status="QUEUED",
        actor=created_by,
    )

    return StartedRun(
        run_id=run_id,
        workflow_id=def_row["workflow_id"],
        slug=def_row["slug"],
        version=def_row["version"],
        status="QUEUED",
        reused=False,
    )


__all__ = ["StartedRun", "start_workflow_run"]
