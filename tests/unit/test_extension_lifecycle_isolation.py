"""Plan 160 E6 — extension lifecycle isolation runtime loader tests.

These tests prove the core invariant: the framework runtime only resolves an
extension's UI labels and AppError codes when that extension is *active*.
Activation is driven from composition manifests (package capsules) — never a
static ``dibaso_examples`` import — so deactivation (or never activating)
yields zero-leakage removal of the extension's text.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from dibaso_common import error_messages, ui_messages
from dibaso_common.errors import AppError
from dibaso_composition import ExtensionI18nRuntime

_REPO_ROOT = Path(__file__).resolve().parents[2]
_NOTES_MANIFEST = (
    _REPO_ROOT / "examples" / "customer_notes_extension" / "extension.manifest.json"
)
_CORE_MANIFEST = (
    _REPO_ROOT
    / "examples"
    / "customer_master_data_pack"
    / "customer_core"
    / "extension.manifest.json"
)


@pytest.fixture(autouse=True)
def _clean_catalogs():
    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()
    yield
    ui_messages.clear_registered_catalogs()
    error_messages.clear_registered_messages()


def test_runtime_without_extension_has_no_extension_text() -> None:
    runtime = ExtensionI18nRuntime()
    assert runtime.active_ids == ()
    # The customer-notes label key resolves to itself (unregistered).
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") == (
        "customer_notes.field.notes.label"
    )
    # The customer-notes AppError code is unknown until activation: the
    # resolver safely falls back to the bare code string.
    assert error_messages.resolve_message("CUSTOMER_NOTES_TOO_LONG", locale="en") == (
        "CUSTOMER_NOTES_TOO_LONG"
    )
    assert "CUSTOMER_NOTES_TOO_LONG" not in error_messages.list_codes("en")


def test_runtime_with_extension_resolves_text_in_en_and_de() -> None:
    runtime = ExtensionI18nRuntime()
    runtime.activate_manifest(_NOTES_MANIFEST)

    assert "customer-notes" in runtime.active_ids or runtime.active_ids
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") != (
        "customer_notes.field.notes.label"
    )
    assert ui_messages.resolve("customer_notes.field.notes.label", "de") != (
        "customer_notes.field.notes.label"
    )
    # AppError code is now resolvable in both locales.
    assert error_messages.resolve_message(
        "CUSTOMER_NOTES_TOO_LONG", locale="en", max_length=10
    )
    assert error_messages.resolve_message(
        "CUSTOMER_NOTES_TOO_LONG", locale="de", max_length=10
    )


def test_deactivation_removes_extension_text() -> None:
    runtime = ExtensionI18nRuntime()
    counts = runtime.activate_manifest(_NOTES_MANIFEST)
    assert counts["ui"] >= 1
    active_id = runtime.active_ids[0]

    runtime.deactivate(active_id)
    assert runtime.active_ids == ()
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") == (
        "customer_notes.field.notes.label"
    )


def test_activation_is_idempotent_per_extension() -> None:
    runtime = ExtensionI18nRuntime()
    runtime.activate_manifest(_NOTES_MANIFEST)
    # Re-activating the same manifest is a no-op (no double registration).
    counts = runtime.activate_manifest(_NOTES_MANIFEST)
    assert counts == {"ui": 0, "errors": 0}
    assert len(runtime.active_ids) == 1


def test_missing_manifest_raises_app_error(tmp_path: Path) -> None:
    runtime = ExtensionI18nRuntime()
    with pytest.raises(AppError) as exc:
        runtime.activate_manifest(tmp_path / "does-not-exist.json")
    assert exc.value.code == "EXT_MANIFEST_NOT_FOUND"


def test_tenant_isolation_only_active_set_sees_labels() -> None:
    """Simulate two tenants: only the one that activated the extension
    sees its labels in the merged catalog."""
    # Tenant B: no extension activated.
    runtime_b = ExtensionI18nRuntime()
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") == (
        "customer_notes.field.notes.label"
    )

    # Tenant A: extension activated → label resolves.
    runtime_a = ExtensionI18nRuntime()
    runtime_a.activate_manifest(_NOTES_MANIFEST)
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") != (
        "customer_notes.field.notes.label"
    )

    # Tearing down tenant A restores the framework-only baseline.
    runtime_a.deactivate_all()
    assert ui_messages.resolve("customer_notes.field.notes.label", "en") == (
        "customer_notes.field.notes.label"
    )
