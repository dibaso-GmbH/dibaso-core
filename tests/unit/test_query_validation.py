"""Tests for query validation (join safety and approval rules)."""

from __future__ import annotations

from uuid import uuid4

from dibaso_query_contracts.models import (
    FieldClassification,
    QueryClass,
    RelationshipCatalogEntry,
)
from dibaso_query_contracts.specs import QuerySpecV1

from dibaso_query_catalog.validation import validate_spec


SNAPSHOT = uuid4()


def _rel(rel_id: str, depth: int = 1) -> RelationshipCatalogEntry:
    return RelationshipCatalogEntry(
        effective_snapshot_id=SNAPSHOT,
        relationship_id=rel_id,
        source_table_fqn="a",
        source_column="fk",
        target_table_fqn="b",
        target_column="pk",
        depth_cost=depth,
    )


class TestValidation:
    def test_single_table_lookup_auto_approved(self):
        spec = QuerySpecV1(
            query_key="test/lookup",
            table_fqn="test.widget",
            query_class=QueryClass.LOOKUP,
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        result = validate_spec(spec)
        assert result.passed
        assert result.approval_method == "AUTO_RULE"

    def test_cartesian_join_rejected(self):
        spec = QuerySpecV1(
            query_key="test/bad_join",
            table_fqn="test.widget",
            sql_template="SELECT * FROM test.widget",
            join_paths=["nonexistent_relationship"],
        )
        result = validate_spec(spec, declared_relationships={})
        assert not result.passed
        assert any("not found" in v for v in result.violations)

    def test_depth_exceeding_max_rejected(self):
        rels = {
            "r1": _rel("r1", 2),
            "r2": _rel("r2", 2),
        }
        spec = QuerySpecV1(
            query_key="test/deep",
            table_fqn="test.widget",
            sql_template="SELECT * FROM test.widget",
            join_paths=["r1", "r2"],
        )
        result = validate_spec(spec, declared_relationships=rels, max_join_depth=3)
        assert not result.passed
        assert any("exceeds max" in v for v in result.violations)

    def test_financial_query_requires_capabilities(self):
        spec = QuerySpecV1(
            query_key="test/financial",
            table_fqn="billing.invoice",
            sql_template="SELECT * FROM billing.invoice",
            classification=FieldClassification.FINANCIAL_SENSITIVE,
            # no required_capabilities
        )
        result = validate_spec(spec)
        assert not result.passed
        assert any("required_capability" in v for v in result.violations)

    def test_financial_query_with_caps_passes(self):
        spec = QuerySpecV1(
            query_key="test/financial",
            table_fqn="billing.invoice",
            sql_template="SELECT * FROM billing.invoice",
            classification=FieldClassification.FINANCIAL_SENSITIVE,
            required_capabilities=["financial_read"],
        )
        result = validate_spec(spec)
        assert result.passed

    def test_first_financial_access_requires_hitl(self):
        spec = QuerySpecV1(
            query_key="test/financial",
            table_fqn="billing.invoice",
            sql_template="SELECT * FROM billing.invoice",
            classification=FieldClassification.FINANCIAL_SENSITIVE,
            required_capabilities=["financial_read"],
        )
        result = validate_spec(spec, is_first_financial_access=True)
        assert result.passed
        assert result.approval_method == "HUMAN_HITL"

    def test_additive_change_auto_approved(self):
        spec = QuerySpecV1(
            query_key="test/lookup",
            table_fqn="test.widget",
            query_class=QueryClass.LOOKUP,
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        result = validate_spec(spec, prior_version_diff="additive")
        assert result.approval_method == "AUTO_RULE"

    def test_structural_change_requires_hitl(self):
        spec = QuerySpecV1(
            query_key="test/lookup",
            table_fqn="test.widget",
            query_class=QueryClass.LOOKUP,
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        result = validate_spec(spec, prior_version_diff="structural")
        assert result.approval_method == "HUMAN_HITL"

    def test_relationship_expansion_above_depth_2_hitl(self):
        rels = {"r1": _rel("r1", 3)}
        spec = QuerySpecV1(
            query_key="test/expand",
            table_fqn="test.widget",
            query_class=QueryClass.RELATIONSHIP_EXPANSION,
            sql_template="SELECT * FROM test.widget",
            join_paths=["r1"],
        )
        result = validate_spec(spec, declared_relationships=rels)
        assert result.passed
        assert result.approval_method == "HUMAN_HITL"
