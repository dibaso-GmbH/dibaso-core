"""Tests for query validation (join safety and approval rules)."""

from uuid import uuid4

import pytest
from dibaso_query_catalog.validation import validate_spec
from dibaso_query_contracts.models import (
    FieldClassification,
    QueryClass,
    QuerySpec,
    RelationshipCatalogEntry,
)

LOOKUP = QuerySpec(query_key="test/q", table_fqn="test.widget", sql_template="SELECT 1")
FINANCIAL = {
    "classification": FieldClassification.FINANCIAL_SENSITIVE,
    "required_capabilities": ["financial_read"],
}


def _rels(*depths: int) -> dict[str, RelationshipCatalogEntry]:
    return {
        f"r{i}": RelationshipCatalogEntry(
            effective_snapshot_id=uuid4(),
            relationship_id=f"r{i}",
            source_table_fqn="a",
            source_column="fk",
            target_table_fqn="b",
            target_column="pk",
            depth_cost=depth,
        )
        for i, depth in enumerate(depths)
    }


@pytest.mark.parametrize(
    ("update", "kwargs", "violation"),
    [
        ({"join_paths": ["missing"]}, {}, "not found"),
        ({"join_paths": ["r0", "r1"]}, {"declared_relationships": _rels(2, 2)}, "exceeds max"),
        ({"classification": FieldClassification.FINANCIAL_SENSITIVE}, {}, "required_capability"),
    ],
)
def test_rejected(update: dict, kwargs: dict, violation: str):
    result = validate_spec(LOOKUP.model_copy(update=update), **kwargs)
    assert not result.passed
    assert result.approval_method == "REJECTED"
    assert any(violation in v for v in result.violations)


@pytest.mark.parametrize(
    ("update", "kwargs", "method"),
    [
        ({}, {}, "AUTO_RULE"),
        ({}, {"prior_version_diff": "additive"}, "AUTO_RULE"),
        ({}, {"prior_version_diff": "structural"}, "HUMAN_HITL"),
        (FINANCIAL, {}, "DETERMINISTIC_CHECK"),
        (FINANCIAL, {"is_first_financial_access": True}, "HUMAN_HITL"),
        (
            {"query_class": QueryClass.RELATIONSHIP_EXPANSION, "join_paths": ["r0"]},
            {"declared_relationships": _rels(3)},
            "HUMAN_HITL",
        ),
    ],
)
def test_approval_method(update: dict, kwargs: dict, method: str):
    result = validate_spec(LOOKUP.model_copy(update=update), **kwargs)
    assert result.passed
    assert result.approval_method == method
