"""Unit tests for the runtime UI overlay registry (plan 162 R1)."""

from __future__ import annotations

from dibaso_ui_runtime.ui_overlay import (
    UiDiffOverlay,
    card_form_for_entity,
    entity_for_card_form,
)


def _base_card_view() -> dict:
    return {
        "entity": "customer",
        "viewKey": "default",
        "header": {"titleField": "full_name"},
        "tabs": [
            {
                "key": "general",
                "title": "General",
                "sections": [
                    {"key": "contact_information", "title": "Contact", "fields": ["city"]},
                ],
            }
        ],
    }


def _bank_tab_diff() -> dict:
    return {
        "form": "customer_detail",
        "patch": {
            "action": "add_tab",
            "tab": {
                "key": "bank_accounts",
                "titleKey": "bank_account.tab.bank_accounts.title",
                "lazyLoad": True,
                "components": [
                    {"kind": "inline_grid", "entity": "party_bank_account"},
                ],
            },
        },
    }


def test_form_entity_mapping_roundtrip() -> None:
    assert card_form_for_entity("customer") == "customer_detail"
    assert entity_for_card_form("customer_detail") == "customer"
    assert entity_for_card_form("not_a_form") is None


def test_add_tab_folds_tab_into_card_view() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff("party-bank-accounts", _bank_tab_diff())

    result = overlay.apply_card_view("customer", _base_card_view())

    tab_keys = [t["key"] for t in result["tabs"]]
    assert tab_keys == ["general", "bank_accounts"]
    bank = result["tabs"][1]
    assert bank["titleKey"] == "bank_account.tab.bank_accounts.title"


def test_apply_does_not_mutate_input() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff("party-bank-accounts", _bank_tab_diff())
    base = _base_card_view()
    overlay.apply_card_view("customer", base)
    assert [t["key"] for t in base["tabs"]] == ["general"]


def test_unregister_removes_tab_clean_uninstall() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff("party-bank-accounts", _bank_tab_diff())
    overlay.unregister("party-bank-accounts")
    result = overlay.apply_card_view("customer", _base_card_view())
    assert [t["key"] for t in result["tabs"]] == ["general"]
    assert overlay.active_extension_ids == ()


def test_unmatched_form_is_noop() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff(
        "x", {"form": "vendor_detail", "patch": {"action": "add_tab", "tab": {"key": "z"}}}
    )
    result = overlay.apply_card_view("customer", _base_card_view())
    assert [t["key"] for t in result["tabs"]] == ["general"]


def test_duplicate_tab_key_not_appended_twice() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff("a", _bank_tab_diff())
    overlay.register_diff("b", _bank_tab_diff())
    result = overlay.apply_card_view("customer", _base_card_view())
    assert [t["key"] for t in result["tabs"]].count("bank_accounts") == 1


def test_add_section_and_add_field() -> None:
    overlay = UiDiffOverlay()
    overlay.register_diff(
        "sec",
        {
            "form": "customer_detail",
            "patch": {
                "action": "add_section",
                "tab": "general",
                "section": {"key": "extra", "title": "Extra", "fields": ["a"]},
            },
        },
    )
    overlay.register_diff(
        "fld",
        {
            "form": "customer_detail",
            "patch": {
                "action": "add_field",
                "tab": "general",
                "section": "contact_information",
                "field": "linkedin_profile_url",
            },
        },
    )
    result = overlay.apply_card_view("customer", _base_card_view())
    general = result["tabs"][0]
    section_keys = [s["key"] for s in general["sections"]]
    assert "extra" in section_keys
    contact = next(s for s in general["sections"] if s["key"] == "contact_information")
    assert "linkedin_profile_url" in contact["fields"]
