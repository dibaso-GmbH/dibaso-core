"""Release of a column toward external AI models (plan 199 C2).

A request starts the ``ai-field-release`` workflow; a tenant admin other than the requester approves it,
and the system step ``ai.release_field`` stores the release in the tenant setting ``ai-clearance.releases``.
"""

from collections.abc import Mapping
from datetime import date
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.clearance import RELEASES, ai_level
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import read_tenant_setting, write_tenant_setting
from dibaso_workflows.launcher import start_workflow_run

from .registry import default_examples_dir
from .workflow_definitions import ensure_core_workflow_definition

SLUG = "ai-field-release"
MAX_DAYS = 90


async def request_release(
    pool: Any,
    ctx: SecurityContext,
    labels: Mapping[str, tuple[str, str]],
    *,
    column: str,
    until: date,
    reason: str,
) -> dict[str, Any]:
    """Start the approval of a release; AI_RELEASE_NOT_POSSIBLE when no release can open the column or the day is not within the next 90."""
    label = labels.get(column, (None, None))
    if (
        ai_level(*label, "EXTERNAL") == "CLEAR"
        or ai_level(*label, "EXTERNAL", True) != "CLEAR"
        or not 0 <= (until - date.today()).days <= MAX_DAYS
    ):
        raise AppError("AI_RELEASE_NOT_POSSIBLE", meta={"column": column, "max_days": MAX_DAYS})
    await ensure_core_workflow_definition(
        pool,
        ctx,
        slug=SLUG,
        definition_yaml=(default_examples_dir() / "workflows" / "ai_field_release.yaml").read_text(
            encoding="utf-8"
        ),
    )
    run = await start_workflow_run(
        pool,
        ctx,
        slug=SLUG,
        input_json={
            "column": column,
            "until": until.isoformat(),
            "reason": reason,
            "require_distinct_approver": True,
            "require_assignee_role": True,
        },
        platform=True,
    )
    return {"run_id": str(run.run_id), "column": column, "until": until.isoformat()}


async def apply_release(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """System step: add the approved release to the tenant's releases."""
    release = task_input["run_input"]
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "SELECT pg_advisory_xact_lock(hashtext($1))", f"{ctx.tenant_id}{RELEASES}"
        )
        releases = await read_tenant_setting(conn, ctx.tenant_id, RELEASES, {})
        await write_tenant_setting(
            conn, ctx, RELEASES, {**releases, release["column"]: release["until"]}
        )
    return {"column": release["column"], "until": release["until"]}
