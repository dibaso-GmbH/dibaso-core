"""Tests for the query introspection pipeline."""

from uuid import uuid4

import pytest
import sqlalchemy as sa
from dibaso_common.errors import AppError
from dibaso_query_contracts.models import EXTERNAL_AI_LEVEL, FieldClassification, OwnerKind
from dibaso_query_introspection.extension_scan import scan_extension_snapshot
from dibaso_query_introspection.sqlalchemy_scan import audit_report, scan_metadata
from sqlalchemy import Column, MetaData, Table, Text
from sqlalchemy.dialects.postgresql import UUID


def _info(desc: str, **overrides) -> dict:
    base = {
        "description": desc,
        "classification": "INTERNAL",
        "visibility_scope": "TENANT_PUBLIC",
        "default_masking_policy": "NONE",
        "field_owner_kind": "core",
        "field_owner_id": None,
        "queryable": True,
        "writable": False,
    }
    base.update(overrides)
    return base


def _build_test_metadata() -> MetaData:
    meta = MetaData()
    Table(
        "widget",
        meta,
        Column("widget_id", UUID(as_uuid=True), primary_key=True, info=_info("PK")),
        Column("name", Text, nullable=False, info=_info("Widget name")),
        Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_info("Tenant")),
        schema="test",
    )
    Table(
        "widget_part",
        meta,
        Column("part_id", UUID(as_uuid=True), primary_key=True, info=_info("PK")),
        Column(
            "widget_id",
            UUID(as_uuid=True),
            sa.ForeignKey("test.widget.widget_id"),
            nullable=True,
            info=_info("FK to widget"),
        ),
        Column("label", Text, nullable=False, info=_info("Part label")),
        schema="test",
    )
    return meta


class TestSqlalchemyScan:
    def test_produces_correct_column_entries(self):
        meta = _build_test_metadata()
        snapshot_id = uuid4()
        cols, rels = scan_metadata(meta, snapshot_id)

        assert len(cols) == 6
        names = {(c.table_fqn, c.column_name) for c in cols}
        assert ("test.widget", "widget_id") in names
        assert ("test.widget", "name") in names
        assert ("test.widget_part", "widget_id") in names

    def test_fk_detection_produces_relationship(self):
        meta = _build_test_metadata()
        snapshot_id = uuid4()
        _, rels = scan_metadata(meta, snapshot_id)

        assert len(rels) == 1
        rel = rels[0]
        assert rel.source_table_fqn == "test.widget_part"
        assert rel.source_column == "widget_id"
        assert rel.target_table_fqn == "test.widget"
        assert rel.target_column == "widget_id"
        assert rel.cardinality == "many_to_one"

    @pytest.mark.parametrize(
        ("fk_column", "extra", "cardinality"),
        [
            ({}, [], "many_to_one"),
            ({"index": True}, [], "many_to_one"),
            ({}, [sa.Index("ix", "parent_id", "id", unique=True)], "many_to_one"),
            ({"unique": True}, [], "one_to_one"),
            ({"index": True, "unique": True}, [], "one_to_one"),
            ({}, [sa.UniqueConstraint("parent_id")], "one_to_one"),
            ({"primary_key": True}, [], "one_to_one"),
        ],
    )
    def test_cardinality_follows_fk_uniqueness(self, fk_column, extra, cardinality):
        meta = MetaData()
        Table("parent", meta, Column("id", Text, primary_key=True, info=_info("PK")))
        Table(
            "child",
            meta,
            Column("id", Text, info=_info("Id")),
            Column(
                "parent_id",
                Text,
                sa.ForeignKey("parent.id"),
                nullable=False,
                info=_info("FK"),
                **fk_column,
            ),
            *extra,
        )
        _, rels = scan_metadata(meta, uuid4())
        assert [r.cardinality for r in rels] == [cardinality]

    def test_missing_info_raises_error(self):
        meta = MetaData()
        Table(
            "bad",
            meta,
            Column("id", UUID(as_uuid=True), primary_key=True),
            schema="test",
        )
        with pytest.raises(AppError) as exc:
            scan_metadata(meta, uuid4())
        assert exc.value.code == "QC_MISSING_COLUMN_INFO"

    def test_audit_report_output(self):
        meta = _build_test_metadata()
        report = audit_report(meta, "test-meta")
        assert "# Column.info audit: test-meta" in report
        assert "6 complete" in report
        assert "| test.widget | name | INTERNAL | CLEAR |" in report

    def test_audit_report_withholds_an_unlabelled_column(self):
        meta = MetaData()
        Table("bad", meta, Column("id", UUID(as_uuid=True), primary_key=True), schema="test")
        assert "| test.bad | id | MISSING | NONE |" in audit_report(meta)

    def test_every_classification_has_a_level(self):
        assert set(EXTERNAL_AI_LEVEL) == set(FieldClassification)


class TestExtensionScan:
    def test_extension_columns_have_correct_owner(self):
        snapshot_id = uuid4()
        entity_json = {
            "metadata_patches": [
                {
                    "type": "add_column",
                    "table_fqn": "mdm.customer_profile_ext",
                    "column_name": "notes",
                    "column_type": "TEXT",
                    "nullable": True,
                    "description": "Customer notes",
                    "classification": "CONFIDENTIAL",
                }
            ]
        }
        cols, rels = scan_extension_snapshot(entity_json, snapshot_id, "customer-notes")

        assert len(cols) == 1
        assert cols[0].field_owner_kind == OwnerKind.EXTENSION
        assert cols[0].field_owner_id == "customer-notes"
        assert cols[0].classification == FieldClassification.CONFIDENTIAL

    def test_empty_snapshot_returns_nothing(self):
        snapshot_id = uuid4()
        cols, rels = scan_extension_snapshot({}, snapshot_id, "empty-ext")
        assert cols == []
        assert rels == []

    def test_relationship_patch(self):
        snapshot_id = uuid4()
        entity_json = {
            "metadata_patches": [
                {
                    "type": "add_relationship",
                    "relationship_id": "notes_to_party",
                    "source_table_fqn": "mdm.customer_profile_ext",
                    "source_column": "party_id",
                    "target_table_fqn": "mdm.party",
                    "target_column": "party_id",
                }
            ]
        }
        cols, rels = scan_extension_snapshot(entity_json, snapshot_id, "customer-notes")

        assert len(rels) == 1
        assert rels[0].relationship_id == "notes_to_party"
