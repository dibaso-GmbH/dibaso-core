"""Integration — the Enterprise Core mock builds its RAG context from a real dibaso schema."""

import uuid

import pytest
from enterprise_core_mock import context_builder

pytestmark = pytest.mark.integration


async def test_build_context_reads_schema_and_runs_customer_query(pg_env, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", pg_env.dsn)
    try:
        bundle = await context_builder.build_context(
            query="show customers in Berlin", tenant_id=str(uuid.uuid4()), max_records=5
        )
    finally:
        await context_builder.close_pool()
    assert {t["table_name"] for t in bundle.schema_summary} == {
        "party",
        "person",
        "customer_profile_ext",
        "location",
        "party_location",
        "party_role",
    }
    assert bundle.customer_records == []
