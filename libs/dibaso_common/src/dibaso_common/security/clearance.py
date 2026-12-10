"""AI data clearance (plan 199): the level a model in a zone gets of a column, a payload filtered by it, and the audit record of what a model call carried.

Twin of ``policy/ai_clearance/clearance.rego``. Until placeholders and aggregates exist, only ``CLEAR`` is sent.
A tenant releases a column toward external models until a day (tenant setting ``ai-clearance.releases``,
written by the ``ai-field-release`` workflow); a released column is read like by a local model.
"""

from collections.abc import Collection, Mapping
from datetime import date
from typing import Any, Literal

from dibaso_query_contracts.models import EXTERNAL_AI_LEVEL, AiLevel
from sqlalchemy import MetaData

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability.audit import write_audit_event
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import read_tenant_setting

Zone = Literal["LOCAL", "EXTERNAL"]
RELEASES = "ai-clearance.releases"

_DROP = object()


def column_labels(*metadata: MetaData) -> dict[str, tuple[str, str]]:
    return {
        f"{table.fullname}.{column.name}": (
            column.info["classification"],
            column.info["default_masking_policy"],
        )
        for meta in metadata
        for table in meta.tables.values()
        for column in table.columns
    }


def ai_level(
    classification: str | None, masking: str | None, zone: Zone, released: bool = False
) -> AiLevel:
    external = (
        AiLevel.NONE if masking == "HIDE" else EXTERNAL_AI_LEVEL.get(classification, AiLevel.NONE)
    )
    opened = zone == "LOCAL" or released
    return AiLevel.CLEAR if opened and external is not AiLevel.NONE else external


async def active_releases(pool: Any, ctx: SecurityContext) -> set[str]:
    """The columns the tenant has released toward external models and whose last day has not passed."""
    async with rls_connection(pool, ctx) as conn:
        releases = await read_tenant_setting(conn, ctx.tenant_id, RELEASES, {})
    return {column for column, until in releases.items() if until >= date.today().isoformat()}


def clear(
    payload: Any,
    schema: Mapping[str, Any],
    labels: Mapping[str, tuple[str, str]],
    zone: Zone,
    released: Collection[str],
) -> tuple[Any, dict[str, dict[str, Any]]]:
    """``payload`` without the values a model in ``zone`` may not read, and each column it holds with its classification, level and count.

    A schema leaf names its column (``x-column``) or, for a value that is no column, its
    classification (``x-classification``); a value with neither has level ``NONE``.
    """
    columns: dict[str, dict[str, Any]] = {}

    def walk(value: Any, node: Mapping[str, Any], path: str) -> Any:
        if isinstance(value, dict) and "properties" in node:
            kept = {
                k: walk(v, node["properties"].get(k, {}), f"{path}.{k}") for k, v in value.items()
            }
            return {k: v for k, v in kept.items() if v is not _DROP}
        if isinstance(value, list) and "items" in node:
            kept = [walk(v, node["items"], f"{path}[]") for v in value]
            return _DROP if kept and all(v is _DROP for v in kept) else kept
        column = node.get("x-column")
        classification, masking = labels.get(column, (node.get("x-classification"), None))
        if value is None:
            return value
        level = ai_level(classification, masking, zone, column in released)
        columns.setdefault(
            column or path, {"classification": classification, "level": level, "count": 0}
        )["count"] += 1
        return value if level is AiLevel.CLEAR else _DROP

    return walk(payload, schema, ""), columns


async def record_clearance(
    pool: Any, ctx: SecurityContext, *, purpose: str, name: str, **payload: Any
) -> None:
    """One audit row per model call: zone, mode, each column with classification, level and count, the columns not sent; never a value."""
    async with rls_connection(pool, ctx) as conn:
        await write_audit_event(
            conn,
            tenant_id=ctx.tenant_id,
            principal_id=ctx.principal_id,
            actor_type="AGENT",
            event_type="AI_DATA_CLEARANCE",
            object_type=purpose,
            object_id=name,
            payload=payload,
        )
