"""CORE workflow definition seeding (plan 170 E1).

The extension approval workflow ships as a platform-owned CORE definition. It
is authored in ``examples/workflows/extension_approval.yaml`` (the single
source of truth, also exercised by the compile CI gate) and registered into
``workflow.biz_workflow_definition`` per tenant on demand.

Registration is **idempotent**: a definition is inserted only when no enabled
row with the same ``slug`` and ``definition_hash`` already exists for the
tenant. This makes it safe to call lazily at activation time and from a
bootstrap routine.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.compiler import compile as compile_workflow

from .registry import default_examples_dir

EXTENSION_APPROVAL_SLUG = "extension-approval"


def extension_approval_yaml_path() -> Path:
    """Filesystem location of the canonical CORE approval workflow."""
    return default_examples_dir() / "workflows" / "extension_approval.yaml"


def load_extension_approval_yaml() -> str:
    """Read the canonical extension-approval workflow YAML."""
    return extension_approval_yaml_path().read_text(encoding="utf-8")


@log_call("ensure_core_workflow_definition")
async def ensure_core_workflow_definition(
    pool: Any,
    ctx: SecurityContext,
    *,
    slug: str,
    definition_yaml: str,
    version: str = "0.1.0",
) -> dict[str, Any]:
    """Idempotently register one CORE workflow definition for ``ctx.tenant_id``.

    Returns ``{"workflow_id", "created": bool, "version_ordinal"}``.
    """
    # Validate before persisting — never store a definition that cannot compile.
    compile_workflow(definition_yaml)
    definition_hash = hashlib.sha256(definition_yaml.encode()).hexdigest()
    created_by = str(ctx.principal_id or ctx.subject or "system")

    sql_existing = """
    SELECT workflow_id, version_ordinal
    FROM workflow.biz_workflow_definition
    WHERE slug = $1 AND definition_hash = $2 AND tenant_id = $3
      AND enabled = true AND source_kind = 'PLATFORM'
    ORDER BY version_ordinal DESC LIMIT 1
    """
    sql_ordinal = """
    SELECT COALESCE(MAX(version_ordinal), 0) + 1 AS next_ordinal
    FROM workflow.biz_workflow_definition
    WHERE slug = $1 AND tenant_id = $2
    """
    sql_insert = """
    INSERT INTO workflow.biz_workflow_definition
        (tenant_id, slug, version, version_ordinal, enabled, schedule_json,
         definition_yaml, definition_hash, source_kind, source_ref, created_by)
    VALUES ($1, $2, $3, $4, true, NULL, $5, $6, 'PLATFORM', $7, $8)
    RETURNING workflow_id, version_ordinal
    """
    async with rls_connection(pool, ctx) as conn:
        existing = await conn.fetchrow(sql_existing, slug, definition_hash, ctx.tenant_id)
        if existing:
            return {
                "workflow_id": existing["workflow_id"],
                "created": False,
                "version_ordinal": existing["version_ordinal"],
            }
        ordinal_row = await conn.fetchrow(sql_ordinal, slug, ctx.tenant_id)
        next_ordinal = ordinal_row["next_ordinal"]
        row = await conn.fetchrow(
            sql_insert,
            ctx.tenant_id,
            slug,
            version,
            next_ordinal,
            definition_yaml,
            definition_hash,
            f"core:{slug}",
            created_by,
        )
    return {
        "workflow_id": row["workflow_id"],
        "created": True,
        "version_ordinal": row["version_ordinal"],
    }


@log_call("seed_core_workflow_definitions")
async def seed_core_workflow_definitions(pool: Any, ctx: SecurityContext) -> dict[str, Any]:
    """Register every platform CORE workflow for ``ctx.tenant_id``."""
    return {
        EXTENSION_APPROVAL_SLUG: await ensure_core_workflow_definition(
            pool,
            ctx,
            slug=EXTENSION_APPROVAL_SLUG,
            definition_yaml=load_extension_approval_yaml(),
        ),
    }


__all__ = [
    "EXTENSION_APPROVAL_SLUG",
    "extension_approval_yaml_path",
    "load_extension_approval_yaml",
    "ensure_core_workflow_definition",
    "seed_core_workflow_definitions",
]
