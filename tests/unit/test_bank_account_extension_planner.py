from __future__ import annotations

from dibaso_examples.customer_linkedin_extension import _customer_linkedin_manifest
from dibaso_examples.customer_notes_extension import _customer_notes_manifest
from dibaso_examples.customer_vendor_bank_accounts_extension import (
    _bank_manifest,
    build_customer_vendor_bank_accounts_example,
)
from dibaso_examples.extensions_model import build_execution_plan


def test_bank_account_extension_concurs_with_existing_customer_extensions() -> None:
    plan = build_execution_plan(
        [_customer_notes_manifest(), _customer_linkedin_manifest(), _bank_manifest()]
    )
    assert plan.extension_order == [
        "customer-notes",
        "customer-linkedin-profile",
        "party-bank-accounts",
    ]
    hard_conflicts = [c for c in plan.conflicts if c.severity == "ERROR"]
    assert hard_conflicts == []


def test_bank_account_example_defaults_to_hitl_promotion() -> None:
    spec = build_customer_vendor_bank_accounts_example()
    assert spec["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True
    assert (
        spec["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is False
    )
