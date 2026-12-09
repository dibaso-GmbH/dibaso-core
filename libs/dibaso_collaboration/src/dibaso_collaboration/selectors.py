"""Annotation selectors after the W3C Web Annotation model: one field rule table per selector type."""

from collections.abc import Callable
from typing import Any

from dibaso_common.errors import AppError

from dibaso_collaboration.models import SelectorType


def _text(value: Any) -> bool:
    return isinstance(value, str) and value != ""


def _optional_text(value: Any) -> bool:
    return value is None or isinstance(value, str)


def _range(low: float, high: float = float("inf"), kinds: tuple = (int, float)) -> Callable:
    return lambda value: isinstance(value, kinds) and low <= value <= high


_BOX = ("x", "y", "width", "height")
_COUNT = _range(0, kinds=(int,))
_FIELDS: dict[SelectorType, dict[str, Callable[[Any], bool]]] = {
    SelectorType.WHOLE_RESOURCE: {},
    SelectorType.TEXT_QUOTE: {"exact": _text, "prefix": _optional_text, "suffix": _optional_text},
    SelectorType.TEXT_POSITION: {"start": _COUNT, "end": _COUNT},
    SelectorType.PDF_PAGE_BOX: {"page": _range(1, kinds=(int,)), **dict.fromkeys(_BOX, _range(0))},
    SelectorType.IMAGE_REGION: dict.fromkeys(_BOX, _range(0, 1)),
    SelectorType.EMAIL_PART: {"part_id": _text, "mime_type": _text},
}


def validate_selector(selector_type: SelectorType, data: dict[str, Any]) -> dict[str, Any]:
    """The selector reduced to its known fields; COLLAB_SELECTOR_INVALID names the first bad one."""
    fields = _FIELDS[SelectorType(selector_type)]
    bad = next((key for key, valid in fields.items() if not valid(data.get(key))), None)
    if bad is None and selector_type == SelectorType.TEXT_POSITION and data["end"] <= data["start"]:
        bad = "end"
    if bad:
        raise AppError(
            "COLLAB_SELECTOR_INVALID", meta={"selector_type": selector_type, "field": bad}
        )
    return {key: data[key] for key in fields if data.get(key) is not None}
