from __future__ import annotations

from pathlib import Path


def test_customer_linkedin_example_includes_real_alembic_revision():
    repo_root = Path(__file__).resolve().parents[2]
    rev = (
        repo_root
        / "apps"
        / "core_api"
        / "alembic"
        / "versions"
        / "20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py"
    )
    assert rev.exists()
    text = rev.read_text(encoding="utf-8")
    assert 'op.add_column("customer_profile_ext"' in "".join(text.split())
    assert "linkedin_profile_url" in text
