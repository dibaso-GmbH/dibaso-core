"""Tests for the query catalog compiler."""

from __future__ import annotations

from uuid import uuid4

from dibaso_common.errors import AppError
from dibaso_query_catalog.compiler import (
    compile_all,
    compile_spec,
)
from dibaso_query_contracts.models import (
    FieldClassification,
    QueryClass,
)
from dibaso_query_contracts.specs import QuerySpecV1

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
            raise AssertionError("Should have raised AppError")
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
            raise AssertionError("Should have raised AppError")
        except AppError as e:
            assert e.code == "QC_FORBIDDEN_WRITE"

    def test_write_split_by_newline_rejected(self):
        spec = QuerySpecV1(
            query_key="test.widget/delete",
            table_fqn="test.widget",
            sql_template="SELECT 1;\nDELETE\nFROM test.widget",
        )
        try:
            compile_spec(spec, SNAPSHOT_ID)
            raise AssertionError("Should have raised AppError")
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
            [spec],
            SNAPSHOT_ID,
            existing_versions={"test.widget/lookup": 5},
        )
        assert contracts[0].query_version_ordinal == 6
