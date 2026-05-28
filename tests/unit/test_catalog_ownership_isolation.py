"""Plan 100 P3/P7 guardrail: customer-owned keys/codes never live in base.

If the base ``dibaso_common`` catalogs ever re-introduce a customer key
or error code, this test fails and the offending key is named. The
companion test asserts the extension catalog is the sole owner.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

BASE_UI_DIR = Path(
    "libs/dibaso_common/src/dibaso_common/ui_messages"
).resolve()
BASE_ERR_DIR = Path(
    "libs/dibaso_common/src/dibaso_common/error_messages"
).resolve()
EXT_UI_DIR = Path(
    "libs/dibaso_examples/src/dibaso_examples/i18n/ui"
).resolve()
EXT_ERR_DIR = Path(
    "libs/dibaso_examples/src/dibaso_examples/i18n/errors"
).resolve()

# Patterns that identify customer-owned namespace. The extension MUST own
# every key matching one of these prefixes.
CUSTOMER_UI_PREFIXES = ("entity.customer.", "customer.")
CUSTOMER_ERR_PREFIXES = ("CUSTOMER_",)


def _load(path: Path) -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("locale", ["en", "de"])
def test_base_ui_catalog_has_no_customer_keys(locale: str) -> None:
    base = _load(BASE_UI_DIR / f"{locale}.json")
    offenders = [k for k in base if k.startswith(CUSTOMER_UI_PREFIXES)]
    assert not offenders, (
        f"base ui_messages/{locale}.json must not carry customer-owned keys; "
        f"move {offenders!r} to libs/dibaso_examples/.../i18n/ui/{locale}.json"
    )


@pytest.mark.parametrize("locale", ["en", "de"])
def test_base_error_catalog_has_no_customer_codes(locale: str) -> None:
    base = _load(BASE_ERR_DIR / f"{locale}.json")
    offenders = [k for k in base if k.startswith(CUSTOMER_ERR_PREFIXES)]
    assert not offenders, (
        f"base error_messages/{locale}.json must not carry customer-owned codes; "
        f"move {offenders!r} to libs/dibaso_examples/.../i18n/errors/{locale}.json"
    )


@pytest.mark.parametrize("locale", ["en", "de"])
def test_extension_owns_customer_ui_keys(locale: str) -> None:
    """At least the canonical customer titles live in the extension catalog."""
    ext = _load(EXT_UI_DIR / f"{locale}.json")
    for key in ("entity.customer.title", "entity.customer.title_plural"):
        assert key in ext, (
            f"extension i18n/ui/{locale}.json must own {key!r}"
        )


@pytest.mark.parametrize("locale", ["en", "de"])
def test_extension_owns_customer_error_codes(locale: str) -> None:
    ext = _load(EXT_ERR_DIR / f"{locale}.json")
    for code in (
        "CUSTOMER_INVALID_COUNTRY_CODE",
        "CUSTOMER_INVALID_POSTAL_CODE",
        "CUSTOMER_UPDATE_CONFLICT",
    ):
        assert code in ext, (
            f"extension i18n/errors/{locale}.json must own {code!r}"
        )


def test_resolver_serves_customer_keys_from_extension() -> None:
    """End-to-end: extension registration ⇒ resolver returns extension value."""
    from dibaso_common import ui_messages, error_messages
    from dibaso_examples import (
        register_ui_label_catalogs,
        register_error_message_catalogs,
    )

    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()
    register_ui_label_catalogs()
    register_error_message_catalogs()

    assert ui_messages.resolve("entity.customer.title", "en") == "Customer"
    assert ui_messages.resolve("entity.customer.title", "de") == "Kunde"
    assert error_messages.resolve_message(
        "CUSTOMER_INVALID_COUNTRY_CODE", "en"
    ).startswith("Country code")

    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()


def test_no_extension_key_collides_with_base() -> None:
    """The contributor APIs raise on collision; this test wires that into CI.

    If a developer ever re-adds a customer key to the base catalog after
    the extension has registered it, ``register_catalog`` raises
    ``ValueError`` at startup. We assert here that the current bundled
    catalogs do NOT trip that guard, by performing the registration in
    a clean state.
    """
    from dibaso_common import ui_messages, error_messages
    from dibaso_examples import (
        register_ui_label_catalogs,
        register_error_message_catalogs,
    )

    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()
    try:
        register_ui_label_catalogs()
        register_error_message_catalogs()
    finally:
        ui_messages.clear_registered_catalogs()
        error_messages.clear_registered_messages()
