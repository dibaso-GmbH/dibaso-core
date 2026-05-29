"""Tests for composed UI label catalog contributors (plan 030)."""

from __future__ import annotations

import pytest

from dibaso_common.ui_messages import (
    clear_registered_catalogs,
    register_catalog,
    registered_catalogs,
    resolve,
)
from dibaso_examples import register_customer_core_capsule


@pytest.fixture(autouse=True)
def _clear_catalogs():
    clear_registered_catalogs()
    yield
    clear_registered_catalogs()


def test_extension_catalog_resolves_before_raw_fallback() -> None:
    register_catalog(
        owner="test-extension",
        locale="en",
        messages={"demo_ext.title": "Demo"},
    )
    assert resolve("demo_ext.title", "en") == "Demo"


def test_locale_fallback_checks_extension_language_catalog() -> None:
    register_catalog(
        owner="test-extension",
        locale="de",
        messages={"demo_ext.title": "Demo DE"},
    )
    assert resolve("demo_ext.title", "de-DE") == "Demo DE"


def test_duplicate_extension_key_conflict_fails_fast() -> None:
    register_catalog(
        owner="a",
        locale="en",
        messages={"demo_ext.title": "Demo A"},
    )
    with pytest.raises(ValueError):
        register_catalog(
            owner="b",
            locale="en",
            messages={"demo_ext.title": "Demo B"},
        )


def test_duplicate_same_value_is_idempotent() -> None:
    register_catalog(
        owner="a",
        locale="en",
        messages={"demo_ext.title": "Demo"},
    )
    register_catalog(
        owner="a",
        locale="en",
        messages={"demo_ext.title": "Demo"},
    )
    assert registered_catalogs()["en"]["demo_ext.title"] == "Demo"


def test_conflicting_framework_base_key_fails_fast() -> None:
    from dibaso_common.errors import AppError

    with pytest.raises(AppError) as exc:
        register_catalog(
            owner="bad-extension",
            locale="en",
            messages={"ui.delete.button.label": "Remove"},
        )
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"


def test_customer_example_registers_extension_owned_labels() -> None:
    register_customer_core_capsule()
    catalogs = registered_catalogs()
    assert catalogs["en"]["customer.entity.title"] == "Customer"
    assert catalogs["de"]["customer.entity.title"] == "Kunde"
    assert resolve("customer.entity.title", "de-DE") == "Kunde"
