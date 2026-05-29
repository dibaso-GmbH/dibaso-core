"""Unit tests for the lifecycle-isolated extension UI runtime (plan 162 R2)."""

from __future__ import annotations

from pathlib import Path

from dibaso_composition import ExtensionUiRuntime
from dibaso_ui_runtime.ui_overlay import UiDiffOverlay

_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
_BANK_MANIFEST = (
    _EXAMPLES / "customer_vendor_bank_accounts_extension" / "extension.manifest.json"
)


def test_activate_registers_customer_detail_diff() -> None:
    overlay = UiDiffOverlay()
    runtime = ExtensionUiRuntime(overlay)
    counts = runtime.activate_manifests([_BANK_MANIFEST])

    assert counts["party-bank-accounts"] >= 1
    assert "party-bank-accounts" in overlay.active_extension_ids

    base = {"entity": "customer", "viewKey": "default", "tabs": [{"key": "general"}]}
    result = overlay.apply_card_view("customer", base)
    tab_keys = [t["key"] for t in result["tabs"]]
    assert "bank_accounts" in tab_keys


def test_deactivate_is_clean() -> None:
    overlay = UiDiffOverlay()
    runtime = ExtensionUiRuntime(overlay)
    runtime.activate_manifest(_BANK_MANIFEST)
    runtime.deactivate("party-bank-accounts")

    assert overlay.active_extension_ids == ()
    base = {"entity": "customer", "viewKey": "default", "tabs": [{"key": "general"}]}
    result = overlay.apply_card_view("customer", base)
    assert [t["key"] for t in result["tabs"]] == ["general"]


def test_activation_idempotent_per_extension() -> None:
    overlay = UiDiffOverlay()
    runtime = ExtensionUiRuntime(overlay)
    first = runtime.activate_manifest(_BANK_MANIFEST)
    second = runtime.activate_manifest(_BANK_MANIFEST)
    assert first >= 1
    assert second == 0
    base = {"entity": "customer", "viewKey": "default", "tabs": [{"key": "general"}]}
    result = overlay.apply_card_view("customer", base)
    assert [t["key"] for t in result["tabs"]].count("bank_accounts") == 1
