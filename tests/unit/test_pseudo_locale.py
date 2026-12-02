"""Unit tests for the en-XA QA pseudo-locale (plan 165 F0)."""

from __future__ import annotations

from dibaso_ui_runtime.pseudo_locale import (
    PSEUDO_LOCALE,
    is_pseudo_locale,
    pseudo_localize,
)


def test_is_pseudo_locale_matches_case_and_separator_insensitively() -> None:
    assert is_pseudo_locale("en-XA")
    assert is_pseudo_locale("EN-xa")
    assert is_pseudo_locale("en_XA")
    assert not is_pseudo_locale("en-US")
    assert not is_pseudo_locale("de-DE")


def test_pseudo_localize_is_deterministic() -> None:
    base = {"page.x": "Save", "page.y": "Hello world"}
    a = pseudo_localize(base)
    b = pseudo_localize(base)
    assert a == b  # stable -> ETag stays stable


def test_pseudo_localize_preserves_placeholders() -> None:
    out = pseudo_localize({"k": "Welcome {name}, you have {count} items"})
    value = out["k"]
    assert "{name}" in value
    assert "{count}" in value


def test_pseudo_localize_expands_and_brackets() -> None:
    out = pseudo_localize({"k": "Save"})
    value = out["k"]
    # Wrapped in brackets and longer than the source (overflow detection).
    assert value.startswith("[")
    assert value.endswith("]")
    assert len(value) > len("Save")
    # No raw ASCII English left in the accented body (truncate the brackets).
    assert "Save" not in value


def test_pseudo_locale_constant() -> None:
    assert PSEUDO_LOCALE == "en-XA"
