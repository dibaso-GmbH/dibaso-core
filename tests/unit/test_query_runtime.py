"""Tests for the snapshot-keyed query contract cache."""

from uuid import uuid4

from dibaso_query_catalog.cache import QueryCache
from dibaso_query_contracts.models import QueryContract

SNAPSHOT_A = uuid4()
SNAPSHOT_B = uuid4()


def _contract(query_key: str, snapshot_id=SNAPSHOT_A, sql: str = "SELECT 1") -> QueryContract:
    return QueryContract(
        effective_snapshot_id=snapshot_id,
        query_key=query_key,
        sql_text=sql,
        sha256="x",
        query_revision_hash="x",
    )


def test_put_and_get():
    cache = QueryCache()
    cache.put(_contract("q1"), _contract("q2"))
    assert cache.size == 2
    assert cache.get(SNAPSHOT_A, "q1").query_key == "q1"


def test_miss_returns_none():
    assert QueryCache().get(SNAPSHOT_A, "nonexistent") is None


def test_invalidate_clears_only_that_snapshot():
    cache = QueryCache()
    cache.put(_contract("q1"), _contract("q2"), _contract("q3", SNAPSHOT_B))
    cache.invalidate(SNAPSHOT_A)
    assert cache.size == 1
    assert cache.get(SNAPSHOT_A, "q1") is None
    assert cache.get(SNAPSHOT_B, "q3") is not None


def test_same_key_isolated_per_snapshot():
    cache = QueryCache()
    cache.put(_contract("k", SNAPSHOT_A, "SELECT 1"), _contract("k", SNAPSHOT_B, "SELECT 2"))
    assert cache.get(SNAPSHOT_A, "k").sql_text == "SELECT 1"
    assert cache.get(SNAPSHOT_B, "k").sql_text == "SELECT 2"
