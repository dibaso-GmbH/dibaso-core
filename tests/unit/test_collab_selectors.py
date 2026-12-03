"""Unit tests for dibaso_collaboration.selectors."""

from __future__ import annotations

import pytest
from dibaso_collaboration.models import SelectorType
from dibaso_collaboration.selectors import SelectorValidationError, validate_selector

# ── WHOLE_RESOURCE ───────────────────────────────────────────────────────────


def test_whole_resource_valid():
    result = validate_selector(SelectorType.WHOLE_RESOURCE, {})
    assert result == {}


def test_whole_resource_ignores_extra():
    result = validate_selector(SelectorType.WHOLE_RESOURCE, {"extra": "data"})
    assert result == {}


# ── TEXT_QUOTE ───────────────────────────────────────────────────────────────


def test_text_quote_valid_exact_only():
    result = validate_selector(SelectorType.TEXT_QUOTE, {"exact": "hello world"})
    assert result == {"exact": "hello world"}


def test_text_quote_valid_with_context():
    result = validate_selector(
        SelectorType.TEXT_QUOTE, {"exact": "hello", "prefix": "say ", "suffix": " world"}
    )
    assert result == {"exact": "hello", "prefix": "say ", "suffix": " world"}


def test_text_quote_missing_exact():
    with pytest.raises(SelectorValidationError, match="exact"):
        validate_selector(SelectorType.TEXT_QUOTE, {})


def test_text_quote_empty_exact():
    with pytest.raises(SelectorValidationError, match="exact"):
        validate_selector(SelectorType.TEXT_QUOTE, {"exact": ""})


def test_text_quote_non_string_prefix():
    with pytest.raises(SelectorValidationError, match="prefix"):
        validate_selector(SelectorType.TEXT_QUOTE, {"exact": "hi", "prefix": 42})


# ── TEXT_POSITION ────────────────────────────────────────────────────────────


def test_text_position_valid():
    result = validate_selector(SelectorType.TEXT_POSITION, {"start": 0, "end": 10})
    assert result == {"start": 0, "end": 10}


def test_text_position_negative_start():
    with pytest.raises(SelectorValidationError, match=">="):
        validate_selector(SelectorType.TEXT_POSITION, {"start": -1, "end": 10})


def test_text_position_end_not_greater():
    with pytest.raises(SelectorValidationError, match="end"):
        validate_selector(SelectorType.TEXT_POSITION, {"start": 5, "end": 5})


def test_text_position_missing_fields():
    with pytest.raises(SelectorValidationError, match="integer"):
        validate_selector(SelectorType.TEXT_POSITION, {"start": 0})


# ── PDF_PAGE_BOX ─────────────────────────────────────────────────────────────


def test_pdf_page_box_valid():
    result = validate_selector(
        SelectorType.PDF_PAGE_BOX, {"page": 1, "x": 10, "y": 20, "width": 100, "height": 50}
    )
    assert result == {"page": 1, "x": 10, "y": 20, "width": 100, "height": 50}


def test_pdf_page_box_page_zero():
    with pytest.raises(SelectorValidationError, match="page"):
        validate_selector(
            SelectorType.PDF_PAGE_BOX, {"page": 0, "x": 0, "y": 0, "width": 1, "height": 1}
        )


def test_pdf_page_box_missing_field():
    with pytest.raises(SelectorValidationError, match="height"):
        validate_selector(SelectorType.PDF_PAGE_BOX, {"page": 1, "x": 0, "y": 0, "width": 1})


def test_pdf_page_box_negative_dimension():
    with pytest.raises(SelectorValidationError, match=">="):
        validate_selector(
            SelectorType.PDF_PAGE_BOX, {"page": 1, "x": -1, "y": 0, "width": 1, "height": 1}
        )


# ── IMAGE_REGION ─────────────────────────────────────────────────────────────


def test_image_region_valid():
    result = validate_selector(
        SelectorType.IMAGE_REGION, {"x": 0.1, "y": 0.2, "width": 0.5, "height": 0.3}
    )
    assert result == {"x": 0.1, "y": 0.2, "width": 0.5, "height": 0.3}


def test_image_region_out_of_range():
    with pytest.raises(SelectorValidationError, match="between 0 and 1"):
        validate_selector(
            SelectorType.IMAGE_REGION, {"x": 1.5, "y": 0, "width": 0.5, "height": 0.5}
        )


def test_image_region_missing_field():
    with pytest.raises(SelectorValidationError, match="width"):
        validate_selector(SelectorType.IMAGE_REGION, {"x": 0, "y": 0, "height": 0.5})


# ── EMAIL_PART ───────────────────────────────────────────────────────────────


def test_email_part_valid():
    result = validate_selector(
        SelectorType.EMAIL_PART, {"part_id": "1.2", "mime_type": "text/plain"}
    )
    assert result == {"part_id": "1.2", "mime_type": "text/plain"}


def test_email_part_missing_part_id():
    with pytest.raises(SelectorValidationError, match="part_id"):
        validate_selector(SelectorType.EMAIL_PART, {"mime_type": "text/plain"})


def test_email_part_missing_mime_type():
    with pytest.raises(SelectorValidationError, match="mime_type"):
        validate_selector(SelectorType.EMAIL_PART, {"part_id": "1.2"})
