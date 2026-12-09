"""ident_sql fills a literal SQL template with quoted identifiers only."""

from dibaso_common.db.sql import ident_sql


def test_ident_sql_quotes_qualified_and_plain_identifiers() -> None:
    assert (
        ident_sql("DELETE FROM {t} WHERE {c} = $1", t=("mdm", "party"), c="party_id")
        == 'DELETE FROM "mdm"."party" WHERE "party_id" = $1'
    )


def test_ident_sql_doubles_embedded_quotes() -> None:
    assert ident_sql("SELECT {c} FROM x", c='a"; DROP TABLE y; --') == (
        'SELECT "a""; DROP TABLE y; --" FROM x'
    )
