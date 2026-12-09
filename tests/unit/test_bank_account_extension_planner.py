"""The bank-accounts preview concurs with the notes and LinkedIn extensions and defaults to HITL promotion."""

from dibaso_examples.extension_previews import MANIFESTS, build_bank_accounts_preview
from dibaso_examples.extensions_model import build_execution_plan


def test_bank_account_extension_concurs_with_existing_customer_extensions() -> None:
    order = ["customer-notes", "customer-linkedin-profile", "party-bank-accounts"]
    plan = build_execution_plan([MANIFESTS[e] for e in order])
    assert plan.extension_order == order
    assert [c for c in plan.conflicts if c.severity == "ERROR"] == []


def test_bank_account_example_defaults_to_hitl_promotion() -> None:
    pipeline = build_bank_accounts_preview()["delivery_pipeline"]
    assert pipeline["migration"]["zero_downtime_eligible"] is True
    assert pipeline["promotion_policy"]["auto_promote_default_for_this_example"] is False
