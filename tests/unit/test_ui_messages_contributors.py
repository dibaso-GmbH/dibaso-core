"""Tests for composed UI label catalog contributors (plan 030)."""

from __future__ import annotations

import pytest

from dibaso_common.ui_messages import (
    clear_registered_catalogs,
    register_catalog,
    registered_catalogs,
    resolve,
)
from dibaso_examples import register_ui_label_catalogs


@pytest.fixture(autouse=True)
def _clear_catalogs():
    clear_registered_catalogs()
    yield
    clear_registered_catalogs()


def test_extension_catalog_resolves_before_raw_fallback() -> None:
    register_catalog(
        owner="test-extension",
        locale="en",
        messages={"entity.demo.title": "Demo"},
    )
    assert resolve("entity.demo.title", "en") == "Demo"


def test_locale_fallback_checks_extension_language_catalog() -> None:
    register_catalog(
        owner="test-extension",
        locale="de",
        messages={"entity.demo.title": "Demo DE"},
    )
    assert resolve("entity.demo.title", "de-DE") == "Demo DE"


def test_duplicate_extension_key_conflict_fails_fast() -> None:
    register_catalog(
        owner="a",
        locale="en",
        messages={"entity.demo.title": "Demo A"},
    )
    with pytest.raises(ValueError):
        register_catalog(
            owner="b",
            locale="en",
            messages={"entity.demo.title": "Demo B"},
        )


def test_duplicate_same_value_is_idempotent() -> None:
    register_catalog(
        owner="a",
        locale="en",
        messages={"entity.demo.title": "Demo"},
    )
    register_catalog(
        owner="a",
        locale="en",
        messages={"entity.demo.title": "Demo"},
    )
    assert registered_catalogs()["en"]["entity.demo.title"] == "Demo"


def test_conflicting_framework_base_key_fails_fast() -> None:
    with pytest.raises(ValueError):
        register_catalog(
            owner="bad-extension",
            locale="en",
            messages={"ui.delete.button.label": "Remove"},
        )


def test_customer_example_registers_extension_owned_labels() -> None:
    register_ui_label_catalogs()
    catalogs = registered_catalogs()
    assert catalogs["en"]["entity.customer.title"] == "Customer"
    assert catalogs["de"]["entity.customer.title"] == "Kunde"
    assert resolve("entity.customer.title", "de-DE") == "Kunde"
