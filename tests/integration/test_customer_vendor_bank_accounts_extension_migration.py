from __future__ import annotations

from pathlib import Path


def test_customer_vendor_bank_accounts_example_includes_real_alembic_revision() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    rev = (
        repo_root
        / "apps"
        / "core_api"
        / "alembic"
        / "versions"
        / "20260226_0003_create_party_bank_accounts_tables.py"
    )
    assert rev.exists()
    text = rev.read_text(encoding="utf-8")
    assert "op.create_table(" in text
    assert "bank_account" in text
    assert "party_bank_account" in text
    assert "direct_debit_mandate" in text
