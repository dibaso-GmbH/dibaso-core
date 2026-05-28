"""W3C Web Annotation-inspired selector validation."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError as PydanticValidationError

from dibaso_collaboration.models import SelectorType


class SelectorValidationError(ValueError):
    """Raised when a selector payload is invalid for its declared type."""


def validate_selector(selector_type: SelectorType | str, target_selector_json: dict[str, Any]) -> dict[str, Any]:
    """Validate *target_selector_json* against the rules for *selector_type*.

    Returns the validated (possibly normalised) dict on success.
    Raises :class:`SelectorValidationError` on invalid payloads.
    """
    selector_type = SelectorType(selector_type)
    validator = _VALIDATORS.get(selector_type)
    if validator is None:
        raise SelectorValidationError(f"Unknown selector type: {selector_type}")
    return validator(target_selector_json)


# ── Per-type validators ──────────────────────────────────────────────────────

def _validate_whole_resource(data: dict) -> dict:
    # WHOLE_RESOURCE selectors carry no positional data
    return {}


def _validate_text_quote(data: dict) -> dict:
    exact = data.get("exact")
    if not exact or not isinstance(exact, str):
        raise SelectorValidationError("TEXT_QUOTE requires a non-empty 'exact' string")
    result: dict[str, Any] = {"exact": exact}
    for key in ("prefix", "suffix"):
        val = data.get(key)
        if val is not None:
            if not isinstance(val, str):
                raise SelectorValidationError(f"TEXT_QUOTE '{key}' must be a string")
            result[key] = val
    return result


def _validate_text_position(data: dict) -> dict:
    start = data.get("start")
    end = data.get("end")
    if not isinstance(start, int) or not isinstance(end, int):
        raise SelectorValidationError("TEXT_POSITION requires integer 'start' and 'end'")
    if start < 0 or end < 0:
        raise SelectorValidationError("TEXT_POSITION 'start' and 'end' must be >= 0")
    if end <= start:
        raise SelectorValidationError("TEXT_POSITION 'end' must be > 'start'")
    return {"start": start, "end": end}


def _validate_pdf_page_box(data: dict) -> dict:
    required = ("page", "x", "y", "width", "height")
    for key in required:
        if key not in data:
            raise SelectorValidationError(f"PDF_PAGE_BOX requires '{key}'")
    page = data["page"]
    if not isinstance(page, int) or page < 1:
        raise SelectorValidationError("PDF_PAGE_BOX 'page' must be a positive integer")
    for key in ("x", "y", "width", "height"):
        val = data[key]
        if not isinstance(val, (int, float)):
            raise SelectorValidationError(f"PDF_PAGE_BOX '{key}' must be numeric")
        if val < 0:
            raise SelectorValidationError(f"PDF_PAGE_BOX '{key}' must be >= 0")
    return {k: data[k] for k in required}


def _validate_image_region(data: dict) -> dict:
    required = ("x", "y", "width", "height")
    for key in required:
        if key not in data:
            raise SelectorValidationError(f"IMAGE_REGION requires '{key}'")
    for key in required:
        val = data[key]
        if not isinstance(val, (int, float)):
            raise SelectorValidationError(f"IMAGE_REGION '{key}' must be numeric")
        if not (0 <= val <= 1):
            raise SelectorValidationError(f"IMAGE_REGION '{key}' must be between 0 and 1 (fractional)")
    return {k: data[k] for k in required}


def _validate_email_part(data: dict) -> dict:
    part_id = data.get("part_id")
    mime_type = data.get("mime_type")
    if not part_id or not isinstance(part_id, str):
        raise SelectorValidationError("EMAIL_PART requires a non-empty 'part_id' string")
    if not mime_type or not isinstance(mime_type, str):
        raise SelectorValidationError("EMAIL_PART requires a non-empty 'mime_type' string")
    return {"part_id": part_id, "mime_type": mime_type}


_VALIDATORS = {
    SelectorType.WHOLE_RESOURCE: _validate_whole_resource,
    SelectorType.TEXT_QUOTE: _validate_text_quote,
    SelectorType.TEXT_POSITION: _validate_text_position,
    SelectorType.PDF_PAGE_BOX: _validate_pdf_page_box,
    SelectorType.IMAGE_REGION: _validate_image_region,
    SelectorType.EMAIL_PART: _validate_email_part,
}
