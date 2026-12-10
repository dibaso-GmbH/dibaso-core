"""Unit tests for dibaso_collaboration.selectors."""

import pytest
from dibaso_collaboration.models import SelectorType
from dibaso_collaboration.selectors import validate_selector
from dibaso_common.errors import AppError, app_error_status_code

_BOX = {"x": 10, "y": 20, "width": 100, "height": 50}
_REGION = {"x": 0.1, "y": 0.2, "width": 0.5, "height": 0.3}


@pytest.mark.parametrize(
    ("selector_type", "data", "expected"),
    [
        (SelectorType.WHOLE_RESOURCE, {"extra": "data"}, {}),
        (SelectorType.TEXT_QUOTE, {"exact": "hello world"}, {"exact": "hello world"}),
        (
            SelectorType.TEXT_QUOTE,
            {"exact": "hello", "prefix": "say ", "suffix": " world", "x": 1},
            {"exact": "hello", "prefix": "say ", "suffix": " world"},
        ),
        (SelectorType.TEXT_POSITION, {"start": 0, "end": 10}, {"start": 0, "end": 10}),
        (SelectorType.PDF_PAGE_BOX, {"page": 1, **_BOX}, {"page": 1, **_BOX}),
        (SelectorType.IMAGE_REGION, _REGION, _REGION),
        (
            SelectorType.EMAIL_PART,
            {"part_id": "1.2", "mime_type": "text/plain"},
            {"part_id": "1.2", "mime_type": "text/plain"},
        ),
    ],
)
def test_valid_selector(selector_type, data, expected):
    assert validate_selector(selector_type, data) == expected


@pytest.mark.parametrize(
    ("selector_type", "data", "field"),
    [
        (SelectorType.TEXT_QUOTE, {}, "exact"),
        (SelectorType.TEXT_QUOTE, {"exact": ""}, "exact"),
        (SelectorType.TEXT_QUOTE, {"exact": "hi", "prefix": 42}, "prefix"),
        (SelectorType.TEXT_POSITION, {"start": -1, "end": 10}, "start"),
        (SelectorType.TEXT_POSITION, {"start": 5, "end": 5}, "end"),
        (SelectorType.TEXT_POSITION, {"start": 0}, "end"),
        (SelectorType.PDF_PAGE_BOX, {"page": 0, **_BOX}, "page"),
        (SelectorType.PDF_PAGE_BOX, {"page": 1, "x": 0, "y": 0, "width": 1}, "height"),
        (SelectorType.PDF_PAGE_BOX, {"page": 1, **_BOX, "x": -1}, "x"),
        (SelectorType.IMAGE_REGION, {**_REGION, "x": 1.5}, "x"),
        (SelectorType.IMAGE_REGION, {"x": 0, "y": 0, "height": 0.5}, "width"),
        (SelectorType.EMAIL_PART, {"mime_type": "text/plain"}, "part_id"),
        (SelectorType.EMAIL_PART, {"part_id": "1.2"}, "mime_type"),
    ],
)
def test_invalid_selector_is_a_400_naming_the_field(selector_type, data, field):
    with pytest.raises(AppError) as exc:
        validate_selector(selector_type, data)
    assert (exc.value.code, exc.value.meta["field"]) == ("COLLAB_SELECTOR_INVALID", field)
    assert app_error_status_code(exc.value) == 400
