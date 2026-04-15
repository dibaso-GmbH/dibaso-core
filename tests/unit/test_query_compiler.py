"""Tests for the query catalog compiler."""

from __future__ import annotations

from uuid import uuid4

from dibaso_common.errors import AppError
from dibaso_query_contracts.models import (
    BundleMode,
    FieldClassification,
    QueryClass,
    QueryContract,
    VisibilityScope,
)
from dibaso_query_contracts.specs import QuerySpecV1

from dibaso_query_catalog.compiler import (
    auto_generate_specs,
    compile_all,
    compile_spec,
)


SNAPSHOT_ID = uuid4()


class TestCompileSpec:
    def test_basic_compile(self):
        spec = QuerySpecV1(
            query_key="test.widget/lookup",
            query_class=QueryClass.LOOKUP,
            table_fqn="test.widget",
            sql_template="SELECT widget_id, name FROM test.widget WHERE widget_id = $1",
            param_spec=[{"name": "widget_id", "type": "uuid"}],
        )
        contract = compile_spec(spec, SNAPSHOT_ID)

        assert contract.query_key == "test.widget/lookup"
        assert contract.sha256  # non-empty hash
        assert contract.query_revision_hash  # non-empty hash
        assert contract.approval_status == "PENDING"

    def test_hash_is_deterministic(self):
        spec = QuerySpecV1(
            query_key="test.widget/lookup",
            table_fqn="test.widget",
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        c1 = compile_spec(spec, SNAPSHOT_ID)
        c2 = compile_spec(spec, SNAPSHOT_ID)
        assert c1.sha256 == c2.sha256
        assert c1.query_revision_hash == c2.query_revision_hash

    def test_write_spec_rejected(self):
        spec = QuerySpecV1(
            query_key="test.widget/create",
            table_fqn="test.widget",
            sql_template="INSERT INTO test.widget (name) VALUES ($1)",
        )
        try:
            compile_spec(spec, SNAPSHOT_ID)
            assert False, "Should have raised AppError"
        except AppError as e:
            assert e.code == "QC_FORBIDDEN_WRITE"

    def test_delete_spec_rejected(self):
        spec = QuerySpecV1(
            query_key="test.widget/delete",
            table_fqn="test.widget",
            sql_template="DELETE FROM test.widget WHERE id = $1",
        )
        try:
            compile_spec(spec, SNAPSHOT_ID)
            assert False, "Should have raised AppError"
        except AppError as e:
            assert e.code == "QC_FORBIDDEN_WRITE"

    def test_classification_preserved(self):
        spec = QuerySpecV1(
            query_key="mdm.person/detail",
            table_fqn="mdm.person",
            sql_template="SELECT * FROM mdm.person WHERE party_id = $1",
            classification=FieldClassification.CONFIDENTIAL,
            required_capabilities=["pii_read"],
        )
        contract = compile_spec(spec, SNAPSHOT_ID)
        assert contract.classification == FieldClassification.CONFIDENTIAL
        assert contract.required_capabilities == ["pii_read"]


class TestAutoGenerate:
    def test_generates_three_specs(self):
        specs = auto_generate_specs(
            "test.widget",
            pk_columns=["widget_id"],
            queryable_columns=["widget_id", "name", "tenant_id"],
        )
        assert len(specs) == 3
        keys = {s.query_key for s in specs}
        assert keys == {
            "test.widget/lookup",
            "test.widget/detail",
            "test.widget/list",
        }

    def test_lookup_has_pk_where_clause(self):
        specs = auto_generate_specs(
            "test.widget",
            pk_columns=["widget_id"],
            queryable_columns=["widget_id", "name"],
        )
        lookup = next(s for s in specs if s.query_class == QueryClass.LOOKUP)
        assert "widget_id = $1" in lookup.sql_template

    def test_list_has_limit_offset(self):
        specs = auto_generate_specs(
            "test.widget",
            pk_columns=["widget_id"],
            queryable_columns=["widget_id", "name"],
        )
        list_spec = next(s for s in specs if s.query_class == QueryClass.LIST)
        assert "LIMIT" in list_spec.sql_template
        assert "OFFSET" in list_spec.sql_template


class TestCompileAll:
    def test_version_ordinal_increments(self):
        spec = QuerySpecV1(
            query_key="test.widget/lookup",
            table_fqn="test.widget",
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        contracts = compile_all([spec, spec], SNAPSHOT_ID)
        assert contracts[0].query_version_ordinal == 1
        assert contracts[1].query_version_ordinal == 2

    def test_existing_versions_respected(self):
        spec = QuerySpecV1(
            query_key="test.widget/lookup",
            table_fqn="test.widget",
            sql_template="SELECT * FROM test.widget WHERE id = $1",
        )
        contracts = compile_all(
            [spec], SNAPSHOT_ID,
            existing_versions={"test.widget/lookup": 5},
        )
        assert contracts[0].query_version_ordinal == 6
