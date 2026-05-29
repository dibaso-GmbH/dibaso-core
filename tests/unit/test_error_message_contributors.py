"""Tests for composed AppError message catalog contributors (plan 030)."""

from __future__ import annotations

import pytest

from dibaso_common.error_messages import (
    clear_registered_messages,
    list_codes,
    register_messages,
    registered_messages,
    resolve_message,
)
from dibaso_examples import register_customer_core_capsule


@pytest.fixture(autouse=True)
def _clear_messages():
    clear_registered_messages()
    yield
    clear_registered_messages()


def test_extension_error_message_resolves() -> None:
    register_messages(
        owner="test-extension",
        locale="en",
        messages={"DEMO_ERROR": "Demo {value}"},
    )
    assert resolve_message("DEMO_ERROR", value="ok") == "Demo ok"
    assert "DEMO_ERROR" in list_codes("en")


def test_extension_error_language_fallback() -> None:
    register_messages(
        owner="test-extension",
        locale="de",
        messages={"DEMO_ERROR": "Demo DE"},
    )
    assert resolve_message("DEMO_ERROR", locale="de-DE") == "Demo DE"


def test_duplicate_error_code_conflict_fails_fast() -> None:
    register_messages(
        owner="a",
        locale="en",
        messages={"DEMO_ERROR": "A"},
    )
    with pytest.raises(ValueError):
        register_messages(
            owner="b",
            locale="en",
            messages={"DEMO_ERROR": "B"},
        )


def test_duplicate_same_error_template_is_idempotent() -> None:
    register_messages(
        owner="a",
        locale="en",
        messages={"DEMO_ERROR": "Same"},
    )
    register_messages(
        owner="a",
        locale="en",
        messages={"DEMO_ERROR": "Same"},
    )
    assert registered_messages()["en"]["DEMO_ERROR"] == "Same"


def test_conflicting_framework_error_code_fails_fast() -> None:
    from dibaso_common.errors import AppError

    with pytest.raises(AppError) as exc:
        register_messages(
            owner="bad-extension",
            locale="en",
            messages={"DB_NOT_READY": "No db"},
        )
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"


def test_customer_example_registers_extension_owned_error_messages() -> None:
    register_customer_core_capsule()
    messages = registered_messages()
    assert messages["en"]["CUSTOMER_INVALID_POSTAL_CODE"].startswith("Postal code")
    assert messages["de"]["CUSTOMER_INVALID_POSTAL_CODE"].startswith("Postleitzahl")
    assert "CUSTOMER_UPDATE_CONFLICT" in list_codes("en")
