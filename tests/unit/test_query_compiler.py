"""Tests for the query catalog compiler."""

from pathlib import Path
from uuid import uuid4

import pytest
from dibaso_common.errors import AppError
from dibaso_query_catalog.compiler import compile_all, compile_spec, load_specs_from_directory
from dibaso_query_contracts.models import FieldClassification, QuerySpec

SNAPSHOT_ID = uuid4()
LOOKUP = QuerySpec(
    query_key="test.widget/lookup",
    table_fqn="test.widget",
    sql_template="SELECT * FROM test.widget WHERE id = $1",
)


def test_compile_is_deterministic_and_pending():
    c1 = compile_spec(LOOKUP, SNAPSHOT_ID)
    c2 = compile_spec(LOOKUP, SNAPSHOT_ID)
    assert c1.sha256 == c2.sha256
    assert c1.query_revision_hash == c2.query_revision_hash
    assert c1.approval_status == "PENDING"


@pytest.mark.parametrize(
    ("sql", "operation"),
    [
        ("INSERT INTO test.widget (name) VALUES ($1)", "INSERT"),
        ("DELETE FROM test.widget WHERE id = $1", "DELETE"),
        ("SELECT 1;\ndelete\nFROM test.widget", "DELETE"),
        ("MERGE INTO test.widget USING test.part ON true WHEN MATCHED THEN DELETE", "MERGE"),
        ("CREATE TABLE test.widget_copy AS SELECT 1", "CREATE"),
        ("GRANT SELECT ON test.widget TO public", "GRANT"),
        ("REVOKE SELECT ON test.widget FROM public", "REVOKE"),
        ("COPY test.widget TO STDOUT", "COPY"),
        ("CALL test.rebuild_widgets()", "CALL"),
        ("DO $$ BEGIN PERFORM 1; END $$", "DO"),
        ("COMMENT ON TABLE test.widget IS 'x'", "COMMENT"),
        ("REFRESH MATERIALIZED VIEW test.widget_mv", "REFRESH"),
        ("VACUUM test.widget", "VACUUM"),
        ("SELECT 1;\nlock TABLE test.widget", "LOCK"),
    ],
)
def test_write_sql_rejected(sql: str, operation: str):
    spec = LOOKUP.model_copy(update={"sql_template": sql})
    with pytest.raises(AppError) as exc:
        compile_spec(spec, SNAPSHOT_ID)
    assert exc.value.code == "QC_FORBIDDEN_WRITE"
    assert exc.value.meta["operation"] == operation


def test_classification_preserved():
    spec = LOOKUP.model_copy(
        update={
            "classification": FieldClassification.CONFIDENTIAL,
            "required_capabilities": ["pii_read"],
        }
    )
    contract = compile_spec(spec, SNAPSHOT_ID)
    assert contract.classification == FieldClassification.CONFIDENTIAL
    assert contract.required_capabilities == ["pii_read"]


def test_version_ordinals_continue_from_existing():
    contracts = compile_all([LOOKUP, LOOKUP], SNAPSHOT_ID, existing_versions={LOOKUP.query_key: 5})
    assert [c.query_version_ordinal for c in contracts] == [6, 7]


def test_repo_specs_compile():
    specs = load_specs_from_directory(
        Path(__file__).resolve().parents[2] / "libs/dibaso_query_catalog/query_specs"
    )
    assert len(compile_all(specs, SNAPSHOT_ID)) == len(specs) > 0
