from __future__ import annotations

from dibaso_examples.customer_notes_extension import build_customer_notes_example


def test_customer_notes_extension_order_is_deterministic() -> None:
    preview = build_customer_notes_example()
    plan = preview["execution_plan"]
    assert plan["extension_order"] == ["customer-notes", "customer-logistics-banner"]
    anchor_orders = [
        a for a in plan["ui_anchor_orders"] if a["anchor_control"] == "delivery_instructions"
    ]
    assert anchor_orders
    assert [i["extension_id"] for i in anchor_orders[0]["order"]] == [
        "customer-notes",
        "customer-logistics-banner",
    ]


def test_customer_notes_conflict_is_reported() -> None:
    preview = build_customer_notes_example(include_conflict_example=True)
    codes = {c["code"] for c in preview["execution_plan"]["conflicts"]}
    assert "FIELD_DEFINITION_CONFLICT" in codes


def test_user_override_changes_order() -> None:
    preview = build_customer_notes_example(
        user_overrides=[("customer-logistics-banner", "customer-notes")]
    )
    # Override introduces a cycle because banner already declares after customer-notes.
    codes = {c["code"] for c in preview["execution_plan"]["conflicts"]}
    assert "ORDERING_CYCLE" in codes


from dibaso_examples.customer_extension_bundle import build_customer_bundle_example
from dibaso_examples.customer_linkedin_extension import build_customer_linkedin_example


def test_customer_linkedin_extension_order_is_deterministic() -> None:
    preview = build_customer_linkedin_example()
    plan = preview["execution_plan"]
    assert plan["extension_order"] == ["customer-linkedin-profile", "customer-contact-links-badge"]
    anchor_orders = [a for a in plan["ui_anchor_orders"] if a["anchor_control"] == "email"]
    assert anchor_orders
    assert [i["extension_id"] for i in anchor_orders[0]["order"]] == [
        "customer-linkedin-profile",
        "customer-contact-links-badge",
    ]


def test_customer_bundle_extensions_concur_without_overwrite() -> None:
    preview = build_customer_bundle_example()
    assert preview["extension_order"] == ["customer-notes", "customer-linkedin-profile"]
    hard_conflicts = [c for c in preview["execution_plan"]["conflicts"] if c["severity"] == "ERROR"]
    assert hard_conflicts == []
