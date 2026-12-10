"""Plan 160 E2b — parser-based SQL classifier tests."""

from __future__ import annotations

import pytest
from dibaso_composition.sql_classifier import SqlClassifier


@pytest.fixture()
def classifier() -> SqlClassifier:
    return SqlClassifier()


def test_add_column_is_additive_safe(classifier: SqlClassifier) -> None:
    sql = "ALTER TABLE mdm.customer_profile_ext ADD COLUMN IF NOT EXISTS notes text NULL;"
    assert classifier.classify(sql) == "ADDITIVE_SAFE"


def test_create_table_is_additive_safe(classifier: SqlClassifier) -> None:
    sql = "CREATE TABLE IF NOT EXISTS mdm.bank_account (tenant_id uuid NOT NULL, PRIMARY KEY (tenant_id));"
    assert classifier.classify(sql) == "ADDITIVE_SAFE"
    assert classifier.owned_objects(sql) == ("mdm.bank_account",)


def test_created_columns_names_what_create_table_and_add_column_define(
    classifier: SqlClassifier,
) -> None:
    sql = """
    CREATE TABLE mdm.link (id uuid PRIMARY KEY, party_id uuid REFERENCES mdm.party (party_id));
    ALTER TABLE mdm.link ADD COLUMN note text;
    CREATE INDEX ix_link_party ON mdm.link (party_id);
    ALTER TABLE mdm.link DROP COLUMN note;
    """
    assert classifier.created_columns(sql) == (
        "mdm.link.id",
        "mdm.link.party_id",
        "mdm.link.note",
    )


def test_drop_table_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("DROP TABLE mdm.foo;") == "DESTRUCTIVE"


def test_drop_column_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("ALTER TABLE mdm.foo DROP COLUMN a;") == "DESTRUCTIVE"


def test_alter_column_type_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("ALTER TABLE mdm.foo ALTER COLUMN a TYPE int;") == "DESTRUCTIVE"


def test_rename_column_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("ALTER TABLE mdm.foo RENAME COLUMN a TO b;") == "DESTRUCTIVE"


def test_rename_table_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("ALTER TABLE mdm.foo RENAME TO bar;") == "DESTRUCTIVE"


def test_update_is_backfill(classifier: SqlClassifier) -> None:
    assert classifier.classify("UPDATE mdm.foo SET x = 1;") == "BACKFILL"


def test_insert_is_backfill(classifier: SqlClassifier) -> None:
    assert classifier.classify("INSERT INTO mdm.foo (a) VALUES (1);") == "BACKFILL"


def test_delete_is_destructive(classifier: SqlClassifier) -> None:
    assert classifier.classify("DELETE FROM mdm.foo;") == "DESTRUCTIVE"


def test_unrecognised_statement_is_unknown_even_after_additive(classifier: SqlClassifier) -> None:
    sql = "CREATE TABLE mdm.t (id int); DO $$ BEGIN DROP TABLE platform.tenant; END $$;"
    assert classifier.classify(sql) == "UNKNOWN"


def test_is_forbidden_against_detects_framework_drop(classifier: SqlClassifier) -> None:
    assert classifier.is_forbidden_against("DROP TABLE platform.tenant;", {"platform.tenant"}) == (
        "platform.tenant",
    )


def test_unparsable_is_unknown(classifier: SqlClassifier) -> None:
    assert classifier.classify("this is not sql ;;;") == "UNKNOWN"


def test_owned_objects_does_not_include_reads(classifier: SqlClassifier) -> None:
    sql = "ALTER TABLE mdm.customer_profile_ext ADD COLUMN x text;"
    assert classifier.owned_objects(sql) == ("mdm.customer_profile_ext",)


def test_is_forbidden_against_detects_framework_mutation(classifier: SqlClassifier) -> None:
    sql = "ALTER TABLE mdm.customer ADD COLUMN x text;"
    assert classifier.is_forbidden_against(sql, {"mdm.customer"}) == ("mdm.customer",)


def test_is_forbidden_against_allows_owned_extension_table(classifier: SqlClassifier) -> None:
    sql = "ALTER TABLE mdm.customer_profile_ext ADD COLUMN x text;"
    assert classifier.is_forbidden_against(sql, {"mdm.customer"}) == ()


def test_is_forbidden_against_covers_reserved_framework_schemas(classifier: SqlClassifier) -> None:
    sql = "ALTER TABLE platform.tenant ADD COLUMN backdoor text;"
    assert classifier.is_forbidden_against(sql, set()) == ("platform.tenant",)
