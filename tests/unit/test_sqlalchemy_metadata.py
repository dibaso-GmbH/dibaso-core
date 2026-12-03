from __future__ import annotations

import pytest

pytest.importorskip("sqlalchemy")

from dibaso_examples.sqlalchemy_models import customer_profile_ext, metadata


def test_sqlalchemy_metadata_contains_customer_notes() -> None:
    table = metadata.tables["mdm.customer_profile_ext"]
    assert "notes" in table.c
    assert customer_profile_ext.c.notes.nullable is True


def test_sqlalchemy_metadata_contains_customer_linkedin_profile_url() -> None:
    table = metadata.tables["mdm.customer_profile_ext"]
    assert "linkedin_profile_url" in table.c
    assert customer_profile_ext.c.linkedin_profile_url.nullable is True
