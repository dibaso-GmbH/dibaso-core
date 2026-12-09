"""Server-side FieldSchema validation: a failed rule raises its declared ``errorCode``, else ``VALIDATION_FAILED``; None values and unknown rule kinds pass."""

import re
from collections.abc import Callable
from typing import Any

from dibaso_common.errors import AppError

_RULES: dict[str, Callable[[Any, Any], bool]] = {
    "regex": lambda value, rv: bool(re.fullmatch(str(rv), str(value))),
    "minLength": lambda value, rv: len(str(value)) >= int(rv),
    "maxLength": lambda value, rv: len(str(value)) <= int(rv),
    "min": lambda value, rv: float(value) >= float(rv),
    "max": lambda value, rv: float(value) <= float(rv),
    "enum": lambda value, rv: value in (rv or []),
}


def _passes(value: Any, rule: dict[str, Any]) -> bool:
    check = _RULES.get(rule.get("kind"))
    if value is None or check is None:
        return True
    try:
        return check(value, rule.get("value"))
    except TypeError, ValueError:
        return False


def validate_patch(schema: dict[str, Any], patch: dict[str, Any]) -> None:
    fields_by_key = {f["key"]: f for f in schema.get("fields", [])}
    for fkey, value in patch.items():
        fdef = fields_by_key.get(fkey)
        if fdef is None:
            raise AppError("ENTITY_UNKNOWN_FIELD", meta={"field": fkey})
        if fdef.get("editable") is False:
            raise AppError("ENTITY_FIELD_NOT_EDITABLE", meta={"field": fkey})
        for rule in (fdef.get("validation") or {}).get("rules") or []:
            if _passes(value, rule):
                continue
            if code := rule.get("errorCode"):
                raise AppError(code, meta={"field": fkey, "value": str(value)})
            raise AppError(
                "VALIDATION_FAILED", meta={"field": fkey, "rule": str(rule.get("kind", ""))}
            )
