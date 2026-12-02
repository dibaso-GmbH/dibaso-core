"""Tests for query catalog runtime loader and cache."""

from __future__ import annotations

from uuid import uuid4

import pytest
from dibaso_query_catalog.cache import QueryCache
from dibaso_query_contracts.models import (
    QueryClass,
    QueryContract,
)

SNAPSHOT_A = uuid4()
SNAPSHOT_B = uuid4()


def _make_contract(
    query_key: str = "test/lookup",
    snapshot_id=None,
    sql: str = "SELECT 1",
) -> QueryContract:
    import hashlib

    snapshot_id = snapshot_id or SNAPSHOT_A
    return QueryContract(
        effective_snapshot_id=snapshot_id,
        query_key=query_key,
        query_version_ordinal=1,
        query_class=QueryClass.LOOKUP,
        sql_text=sql,
        param_spec=[],
        sha256=hashlib.sha256(sql.encode()).hexdigest(),
        query_revision_hash=hashlib.sha256(f"{query_key}:{sql}".encode()).hexdigest(),
    )


class TestQueryCache:
    @pytest.fixture
    def cache(self):
        return QueryCache()

    async def test_put_and_get(self, cache):
        contract = _make_contract()
        await cache.put(contract)
        result = await cache.get(SNAPSHOT_A, "test/lookup")
        assert result is not None
        assert result.query_key == "test/lookup"

    async def test_miss_returns_none(self, cache):
        result = await cache.get(SNAPSHOT_A, "nonexistent")
        assert result is None

    async def test_warmup_loads_multiple(self, cache):
        contracts = [
            _make_contract("q1", SNAPSHOT_A),
            _make_contract("q2", SNAPSHOT_A),
            _make_contract("q3", SNAPSHOT_A),
        ]
        await cache.warmup(contracts)
        assert cache.size == 3
        assert await cache.get(SNAPSHOT_A, "q1") is not None
        assert await cache.get(SNAPSHOT_A, "q3") is not None

    async def test_invalidate_clears_snapshot(self, cache):
        await cache.warmup(
            [
                _make_contract("q1", SNAPSHOT_A),
                _make_contract("q2", SNAPSHOT_A),
                _make_contract("q3", SNAPSHOT_B),
            ]
        )
        assert cache.size == 3

        await cache.invalidate(SNAPSHOT_A)
        assert cache.size == 1
        assert await cache.get(SNAPSHOT_A, "q1") is None
        assert await cache.get(SNAPSHOT_B, "q3") is not None

    async def test_flush_clears_all(self, cache):
        await cache.warmup(
            [
                _make_contract("q1", SNAPSHOT_A),
                _make_contract("q2", SNAPSHOT_B),
            ]
        )
        await cache.flush()
        assert cache.size == 0

    async def test_separate_snapshots_isolated(self, cache):
        await cache.put(_make_contract("same_key", SNAPSHOT_A, "SELECT 1"))
        await cache.put(_make_contract("same_key", SNAPSHOT_B, "SELECT 2"))
        assert cache.size == 2
        a = await cache.get(SNAPSHOT_A, "same_key")
        b = await cache.get(SNAPSHOT_B, "same_key")
        assert a.sql_text == "SELECT 1"
        assert b.sql_text == "SELECT 2"
