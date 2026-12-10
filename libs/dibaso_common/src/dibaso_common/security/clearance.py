"""AI data clearance (plan 199): the level a model in a zone gets of a column, a payload filtered by it, and the audit record of what a model call carried.

Twin of ``policy/ai_clearance/clearance.rego``. Until placeholders and aggregates exist, only ``CLEAR`` is sent.
"""

from collections.abc import Mapping
from typing import Any, Literal

from dibaso_query_contracts.models import EXTERNAL_AI_LEVEL, AiLevel
from sqlalchemy import MetaData

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability.audit import write_audit_event
from dibaso_common.security.security_context import SecurityContext

Zone = Literal["LOCAL", "EXTERNAL"]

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


def ai_level(classification: str | None, masking: str | None, zone: Zone) -> AiLevel:
    external = (
        AiLevel.NONE if masking == "HIDE" else EXTERNAL_AI_LEVEL.get(classification, AiLevel.NONE)
    )
    return AiLevel.CLEAR if zone == "LOCAL" and external is not AiLevel.NONE else external


def clear(
    payload: Any, schema: Mapping[str, Any], labels: Mapping[str, tuple[str, str]], zone: Zone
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
        level = ai_level(classification, masking, zone)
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
