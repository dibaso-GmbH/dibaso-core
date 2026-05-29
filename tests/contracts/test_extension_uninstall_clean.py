"""Plan 162 R6 — extension clean-uninstall contract.

Proves that activating the party-bank-accounts extension contributes its
surface (UI tab + German label + error codes) and that deactivating it
removes every contribution with no residue. This is the runtime guarantee
behind requirement #4 ("uninstall an extension to see if it uninstalls
cleanly"): the in-process UI overlay and i18n runtime are the lifecycle
owners, so a deactivate must leave the framework exactly as it was before.
"""

from __future__ import annotations

from pathlib import Path

from dibaso_common import error_messages, ui_messages
from dibaso_composition import ExtensionI18nRuntime, ExtensionUiRuntime
from dibaso_ui_runtime.ui_overlay import UiDiffOverlay

_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
_BANK_MANIFEST = (
    _EXAMPLES / "customer_vendor_bank_accounts_extension" / "extension.manifest.json"
)

_TAB_KEY = "bank_accounts"
_TAB_TITLE_KEY = "bank_account.tab.bank_accounts.title"
_TAB_TITLE_DE = "Bankkonten"
_ERROR_CODES = (
    "BANK_ACCOUNT_INVALID_IBAN",
    "BANK_ACCOUNT_INVALID_BIC",
    "BANK_ACCOUNT_MANDATE_REFERENCE_REQUIRED",
)


def _base_card() -> dict:
    return {"entity": "customer", "viewKey": "default", "tabs": [{"key": "general"}]}


def test_activate_then_clean_uninstall() -> None:
    overlay = UiDiffOverlay()
    ui_runtime = ExtensionUiRuntime(overlay)
    i18n_runtime = ExtensionI18nRuntime()

    # Snapshot the pre-activation framework state so we can assert a clean
    # return after uninstall (no residue).
    base_codes_de = set(error_messages.list_codes("de"))
    assert not (set(_ERROR_CODES) & base_codes_de), "extension codes leaked into base"

    try:
        # --- Activate ---------------------------------------------------
        ui_runtime.activate_manifest(_BANK_MANIFEST)
        i18n_runtime.activate_manifest(_BANK_MANIFEST)

        card = overlay.apply_card_view("customer", _base_card())
        tab_keys = [t["key"] for t in card["tabs"]]
        assert _TAB_KEY in tab_keys, "bank-accounts tab not merged into customer card"

        assert ui_messages.resolve(_TAB_TITLE_KEY, "de") == _TAB_TITLE_DE
        active_codes_de = set(error_messages.list_codes("de"))
        assert set(_ERROR_CODES) <= active_codes_de, "extension error codes not registered"

        # --- Uninstall --------------------------------------------------
        ui_runtime.deactivate("party-bank-accounts")
        i18n_runtime.deactivate("party-bank-accounts")

        # UI residue gone.
        card_after = overlay.apply_card_view("customer", _base_card())
        assert [t["key"] for t in card_after["tabs"]] == ["general"]
        assert overlay.active_extension_ids == ()

        # Label residue gone — resolve falls back to the raw key.
        assert ui_messages.resolve(_TAB_TITLE_KEY, "de") == _TAB_TITLE_KEY

        # Error-code residue gone — back to the pre-activation baseline.
        codes_after = set(error_messages.list_codes("de"))
        assert not (set(_ERROR_CODES) & codes_after), "extension error codes survived uninstall"
        assert codes_after == base_codes_de, "error catalog not restored to baseline"
    finally:
        ui_runtime.deactivate_all()
        i18n_runtime.deactivate_all()
