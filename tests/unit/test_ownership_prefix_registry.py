"""Plan 160 E1 — ownership prefix registry unit tests."""

from __future__ import annotations

import pytest

from dibaso_common.errors import AppError
from dibaso_common.ownership import (
    FRAMEWORK_ERROR_PREFIXES,
    FRAMEWORK_UI_PREFIXES,
    PrefixRegistry,
    assert_extension_error_code,
    assert_extension_ui_key,
    is_framework_error_code,
    is_framework_ui_key,
)


def test_framework_ui_prefixes_detected() -> None:
    assert is_framework_ui_key("page.settings.title")
    assert is_framework_ui_key("nav.workflows")
    assert not is_framework_ui_key("customer.detail.title")
    assert not is_framework_ui_key("customer_notes.field.notes.label")


def test_framework_error_prefixes_detected() -> None:
    assert is_framework_error_code("DB_NOT_READY")
    assert is_framework_error_code("WF_AI_PROVIDER_FAILED")
    assert is_framework_error_code("EXT_CONFLICT")
    assert not is_framework_error_code("CUSTOMER_INVALID_POSTAL_CODE")


def test_assert_extension_ui_key_rejects_framework_prefix() -> None:
    with pytest.raises(AppError) as exc:
        assert_extension_ui_key("page.settings.title", owner="customer")
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"
    assert exc.value.meta["owner"] == "customer"


def test_assert_extension_ui_key_allows_extension_namespace() -> None:
    assert_extension_ui_key("customer_notes.field.notes.label", owner="customer-notes")


def test_assert_extension_error_code_rejects_framework_prefix() -> None:
    with pytest.raises(AppError) as exc:
        assert_extension_error_code("AUTH_FORBIDDEN", owner="customer")
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"


def test_prefix_registry_owner_for_longest_match() -> None:
    reg = PrefixRegistry()
    reg.register("customer-core", ("customer.",))
    reg.register("customer-notes", ("customer_notes.",))
    assert reg.owner_for("customer.detail.title") == "customer-core"
    assert reg.owner_for("customer_notes.field.notes.label") == "customer-notes"
    assert reg.owner_for("page.settings.title") == "framework"
    assert reg.owner_for("unknown.thing") is None


def test_prefix_registry_rejects_double_owner() -> None:
    reg = PrefixRegistry()
    reg.register("a", ("foo.",))
    with pytest.raises(AppError) as exc:
        reg.register("b", ("foo.",))
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"


def test_framework_prefix_tuples_are_nonempty() -> None:
    assert FRAMEWORK_UI_PREFIXES
    assert FRAMEWORK_ERROR_PREFIXES
