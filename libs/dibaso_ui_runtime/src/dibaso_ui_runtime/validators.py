"""FieldSchema.validation enforcement (server-authoritative).

DR06 precedence (010_execution_plan):
  1. Plugin EntityWriter raises domain AppError BEFORE generic validation.
  2. If a rule fails with declared errorCode -> raise that.
  3. Otherwise raise AppError("VALIDATION_FAILED", meta={field, rule}).
"""

from __future__ import annotations


import re
from typing import Any

from dibaso_common.errors import AppError

__all__ = ["validate_patch"]


def _check_rule(value: Any, rule: dict[str, Any]) -> bool:
    kind = rule.get("kind")
    rv = rule.get("value")
    if value is None:
        return True  # nullability handled separately by schema
    try:
        if kind == "regex":
            return bool(re.fullmatch(str(rv), str(value)))
        if kind == "minLength":
            return len(str(value)) >= int(rv)
        if kind == "maxLength":
            return len(str(value)) <= int(rv)
        if kind == "min":
            return float(value) >= float(rv)
        if kind == "max":
            return float(value) <= float(rv)
        if kind == "enum":
            return value in (rv or [])
    except (TypeError, ValueError):
        return False
    return True  # unknown rule kinds are non-blocking


def validate_patch(
    schema: dict[str, Any], patch: dict[str, Any]
) -> None:
    """Enforce per-field validation rules from EntitySchema."""
    fields_by_key = {f["key"]: f for f in schema.get("fields", [])}
    for fkey, value in patch.items():
        fdef = fields_by_key.get(fkey)
        if fdef is None:
            raise AppError("ENTITY_UNKNOWN_FIELD", meta={"field": fkey})
        if fdef.get("editable") is False:
            raise AppError("ENTITY_FIELD_NOT_EDITABLE", meta={"field": fkey})
        rules = (fdef.get("validation") or {}).get("rules") or []
        for rule in rules:
            if _check_rule(value, rule):
                continue
            code = rule.get("errorCode")
            if code:
                raise AppError(
                    code, meta={"field": fkey, "value": str(value)}
                )
            raise AppError(
                "VALIDATION_FAILED",
                meta={"field": fkey, "rule": str(rule.get("kind", ""))},
            )
