from __future__ import annotations

import pytest
from dibaso_address import importer, resolver, sources

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    ("postcode", "locality", "street_line", "expected"),
    [
        ("8001", "Zürich", "Bahnhofstrasse 1", "CH:101168982"),
        ("1204", "Genf", "Rhonestrasse 14", "CH:101456133"),
        ("1201", "Genève", "Lausannerstrasse 15", "CH:101485303"),
        ("2502", "Biel", "Rue de la Gare 10", "CH:101744130"),
        ("2502", "Biel", "Bahnhofstr. 10", "CH:101744130"),
        ("7027", "Calfreisen", "Dorfstrasse 3", "CH:100741092"),
        ("2947", "Charmoille", "Miserez 127", None),
        ("1204", "Genève", "Rue du Rhône 99", None),
        ("8001", "Zürich", "Bahnhofplatz 1", None),
    ],
)
async def test_resolve(pg_env, seed_reference_addresses, postcode, locality, street_line, expected):
    conn = await pg_env.connect()
    try:
        assert await resolver.resolve(conn, "CH", postcode, locality, street_line) == expected
    finally:
        await conn.close()


async def test_reload_retires_missing_rows(pg_env, seed_reference_addresses, tmp_path):
    sample = await sources.fetch("CH", "sample", tmp_path)
    partial = tmp_path / "partial.csv"
    partial.write_text("\n".join(sample.path.read_text().splitlines()[:-1]), encoding="utf-8")
    conn = await pg_env.connect()
    try:
        load_id = await importer.load(conn, "CH", await sources.fetch("CH", str(partial), tmp_path))
        load = await conn.fetchrow(
            "SELECT source_kind, address_count, retired_count FROM mdm.ref_address_load"
            " WHERE load_id = $1",
            load_id,
        )
        assert tuple(load) == ("licensed", 12, 1)
        assert (
            await conn.fetchval("SELECT count(*) FROM mdm.ref_address WHERE retired_at IS NULL")
            == 12
        )
        assert await resolver.resolve(conn, "CH", "2947", "Charmoille", "Miserez 127") == (
            "CH:101086922"
        )
    finally:
        await conn.close()
