"""Plan 160 E2 — manifest-driven extension i18n loader tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from dibaso_common import error_messages, ui_messages
from dibaso_common.errors import AppError
from dibaso_composition.i18n_loader import load_extension_i18n, unload_extension_i18n
from dibaso_composition.models import ExtensionPackage


@pytest.fixture(autouse=True)
def _clean_catalogs():
    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()
    yield
    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()


def _write(root: Path, rel: str, payload: dict) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload), encoding="utf-8")


def _package(root: Path, i18n: dict, extension_id: str = "ext.notes") -> ExtensionPackage:
    return ExtensionPackage(
        extension_id=extension_id,
        version="1.0.0",
        kind="field_extension",
        description="",
        artifacts={"i18n": i18n},
        root_dir=str(root),
    )


def test_activator_registers_ui_and_error_catalogs_from_manifest(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"customer_notes.title": "Notes"})
    _write(tmp_path, "i18n/ui.de.json", {"customer_notes.title": "Notizen"})
    _write(tmp_path, "i18n/errors.en.json", {"CUSTOMER_NOTES_TOO_LONG": "Too long"})
    _write(tmp_path, "i18n/errors.de.json", {"CUSTOMER_NOTES_TOO_LONG": "Zu lang"})
    pkg = _package(
        tmp_path,
        {
            "namespace": "customer_notes.",
            "ui": {"en": "i18n/ui.en.json", "de": "i18n/ui.de.json"},
            "errors": {"en": "i18n/errors.en.json", "de": "i18n/errors.de.json"},
        },
    )
    counts = load_extension_i18n(pkg)
    assert counts == {"ui": 1, "errors": 1}
    assert ui_messages.resolve("customer_notes.title", "de") == "Notizen"
    assert error_messages.resolve_message("CUSTOMER_NOTES_TOO_LONG", locale="de") == "Zu lang"


def test_missing_de_locale_raises_parity(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"customer_notes.title": "Notes"})
    pkg = _package(tmp_path, {"namespace": "customer_notes.", "ui": {"en": "i18n/ui.en.json"}})
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg)
    assert exc.value.code == "EXT_I18N_PARITY"


def test_key_set_mismatch_raises_parity(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"customer_notes.a": "A", "customer_notes.b": "B"})
    _write(tmp_path, "i18n/ui.de.json", {"customer_notes.a": "A"})
    pkg = _package(
        tmp_path,
        {"namespace": "customer_notes.", "ui": {"en": "i18n/ui.en.json", "de": "i18n/ui.de.json"}},
    )
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg)
    assert exc.value.code == "EXT_I18N_PARITY"


def test_placeholder_mismatch_raises(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/errors.en.json", {"CUSTOMER_NOTES_LIMIT": "Max {limit} chars"})
    _write(tmp_path, "i18n/errors.de.json", {"CUSTOMER_NOTES_LIMIT": "Maximal Zeichen"})
    pkg = _package(tmp_path, {"errors": {"en": "i18n/errors.en.json", "de": "i18n/errors.de.json"}})
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg)
    assert exc.value.code == "EXT_I18N_PLACEHOLDER"


def test_namespace_prefix_violation_raises(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"other_ext.title": "X"})
    _write(tmp_path, "i18n/ui.de.json", {"other_ext.title": "X"})
    pkg = _package(
        tmp_path,
        {"namespace": "customer_notes.", "ui": {"en": "i18n/ui.en.json", "de": "i18n/ui.de.json"}},
    )
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg)
    assert exc.value.code == "EXT_I18N_NAMESPACE"


def test_framework_prefix_violation_raises_forbidden_prefix(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"page.title": "X"})
    _write(tmp_path, "i18n/ui.de.json", {"page.title": "X"})
    pkg = _package(tmp_path, {"ui": {"en": "i18n/ui.en.json", "de": "i18n/ui.de.json"}})
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg)
    assert exc.value.code == "EXT_FORBIDDEN_PREFIX"


def test_cross_extension_key_collision_raises(tmp_path: Path) -> None:
    _write(tmp_path, "a/ui.en.json", {"shared.title": "From A"})
    _write(tmp_path, "a/ui.de.json", {"shared.title": "Von A"})
    _write(tmp_path, "b/ui.en.json", {"shared.title": "From B"})
    _write(tmp_path, "b/ui.de.json", {"shared.title": "Von B"})
    pkg_a = _package(
        tmp_path, {"ui": {"en": "a/ui.en.json", "de": "a/ui.de.json"}}, extension_id="ext.a"
    )
    pkg_b = _package(
        tmp_path, {"ui": {"en": "b/ui.en.json", "de": "b/ui.de.json"}}, extension_id="ext.b"
    )
    load_extension_i18n(pkg_a)
    with pytest.raises(AppError) as exc:
        load_extension_i18n(pkg_b)
    assert exc.value.code == "EXT_I18N_COLLISION"
    assert exc.value.message == (
        "Extension ext.b i18n key shared.title collides with an existing owner ext.a."
    )


def test_deactivation_removes_extension_catalog_from_merged_bundle(tmp_path: Path) -> None:
    _write(tmp_path, "i18n/ui.en.json", {"customer_notes.title": "Notes"})
    _write(tmp_path, "i18n/ui.de.json", {"customer_notes.title": "Notizen"})
    pkg = _package(
        tmp_path,
        {"namespace": "customer_notes.", "ui": {"en": "i18n/ui.en.json", "de": "i18n/ui.de.json"}},
    )
    load_extension_i18n(pkg)
    assert "customer_notes.title" in ui_messages.merged_catalog("de")
    unload_extension_i18n(pkg)
    assert "customer_notes.title" not in ui_messages.merged_catalog("de")
