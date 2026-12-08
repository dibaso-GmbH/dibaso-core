"""Execution plans of the customer extension previews: deterministic order, reported conflicts, overrides."""

from dibaso_examples.extension_previews import build_bundle_preview, build_field_preview


def test_customer_notes_extension_order_is_deterministic() -> None:
    plan = build_field_preview("customer-notes")["execution_plan"]
    assert plan["extension_order"] == ["customer-notes", "customer-logistics-banner"]
    anchor_orders = [
        a for a in plan["ui_anchor_orders"] if a["anchor_control"] == "delivery_instructions"
    ]
    assert [i["extension_id"] for i in anchor_orders[0]["order"]] == [
        "customer-notes",
        "customer-logistics-banner",
    ]


def test_customer_notes_conflict_is_reported() -> None:
    plan = build_field_preview("customer-notes", include_conflict_example=True)["execution_plan"]
    assert "FIELD_DEFINITION_CONFLICT" in {c["code"] for c in plan["conflicts"]}


def test_user_override_changes_order() -> None:
    plan = build_field_preview("customer-notes", [("customer-logistics-banner", "customer-notes")])[
        "execution_plan"
    ]
    assert "ORDERING_CYCLE" in {c["code"] for c in plan["conflicts"]}


def test_customer_linkedin_extension_order_is_deterministic() -> None:
    plan = build_field_preview("customer-linkedin")["execution_plan"]
    assert plan["extension_order"] == ["customer-linkedin-profile", "customer-contact-links-badge"]
    anchor_orders = [a for a in plan["ui_anchor_orders"] if a["anchor_control"] == "email"]
    assert [i["extension_id"] for i in anchor_orders[0]["order"]] == [
        "customer-linkedin-profile",
        "customer-contact-links-badge",
    ]


def test_customer_bundle_extensions_concur_without_overwrite() -> None:
    preview = build_bundle_preview()
    assert preview["extension_order"] == ["customer-notes", "customer-linkedin-profile"]
    assert [c for c in preview["execution_plan"]["conflicts"] if c["severity"] == "ERROR"] == []


def test_customer_bundle_is_zero_downtime_eligible() -> None:
    assert (
        build_bundle_preview()["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True
    )
