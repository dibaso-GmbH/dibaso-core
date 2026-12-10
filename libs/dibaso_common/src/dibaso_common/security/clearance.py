"""AI data clearance (plan 199): the level a model in a zone gets of a column, and a payload filtered by it.

Twin of ``policy/ai_clearance/clearance.rego``. Until placeholders and aggregates exist, only ``CLEAR`` is sent.
"""

from collections.abc import Mapping
from typing import Any, Literal

from dibaso_query_contracts.models import EXTERNAL_AI_LEVEL, AiLevel
from sqlalchemy import MetaData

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
) -> tuple[Any, set[str]]:
    """``payload`` without the values a model in ``zone`` may not read, and the columns withheld.

    A schema leaf names its column (``x-column``) or, for a value that is no column, its
    classification (``x-classification``); a value with neither is withheld.
    """
    withheld: set[str] = set()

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
        if value is None or ai_level(classification, masking, zone) is AiLevel.CLEAR:
            return value
        withheld.add(column or path)
        return _DROP

    return walk(payload, schema, ""), withheld
