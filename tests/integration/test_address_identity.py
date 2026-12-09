from __future__ import annotations

import uuid

import pytest
from dibaso_address import importer, resolver, sources

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    ("country", "postcode", "locality", "street_line", "expected"),
    [
        ("CH", "8001", "Zürich", "Bahnhofstrasse 1", "CH:101168982"),
        ("CH", "1204", "Genf", "Rhonestrasse 14", "CH:101456133"),
        ("CH", "1201", "Genève", "Lausannerstrasse 15", "CH:101485303"),
        ("CH", "2502", "Biel", "Rue de la Gare 10", "CH:101744130"),
        ("CH", "2502", "Biel", "Bahnhofstr. 10", "CH:101744130"),
        ("CH", "7027", "Calfreisen", "Dorfstrasse 3", "CH:100741092"),
        ("CH", "2947", "Charmoille", "Miserez 127", None),
        ("CH", "1204", "Genève", "Rue du Rhône 99", None),
        ("CH", "8001", "Zürich", "Bahnhofplatz 1", None),
        ("AT", "1060", "Wien", "Mariahilfer Str. 1", "AT:6809575"),
        ("AT", "1060", "Wien", "Mariahilferstraße 1a", "AT:6809576"),
        ("AT", "2443", "Stotzing", "Schulgasse 1", "AT:5172465"),
        ("AT", "7022", "Schattendorf", "Haidspitzgasse 18", None),
        ("CZ", "779 00", "Olomouc", "Gagarinova 4", "CZ:23238364"),
        ("CZ", "77900", "Olomouc", "Gagarinova 3/4", "CZ:23238364"),
        ("CZ", "77900", "Olomouc", "Gagarinova 8", "CZ:23238372"),
        ("CZ", "77900", "Olomouc", "U Hradiska 42/6", "CZ:27016625"),
        ("CZ", "77900", "Olomouc", "U Hradiska 6", None),
        ("CZ", "27301", "Lhota", "Lhota 34", "CZ:1358049"),
        ("CZ", "75131", "Lhota", "Lhota ev. č. 2", "CZ:11103469"),
        ("DE", "10117", "Berlin", "Unter den Linden 77", "DE:MOCK0001:77"),
        ("DE", "10117", "Berlin", "Friedrichstr. 43", "DE:MOCK0002:43"),
        ("DE", "79539", "Lörrach", "Bahnhof-Str. 5", "DE:MOCK0003:5"),
        ("DE", "79539", "Lörrach", "Hauptstraße 12", "DE:MOCK0004:12"),
        ("DE", "79539", "Lörrach", "Hauptstr. 12 a", "DE:MOCK0005:12A"),
        ("DE", "79539", "Lörrach", "Basler Str. 1", "DE:MOCK0004:1"),
        ("DE", "54619", "Lützkampen", "Hauptstraße 3", "DE:MOCK0007:3"),
        ("DE", "54619", "Bleialf", "Hauptstraße 3", None),
        ("DE", "10117", "Berlin", "Unter den Linden 99", None),
        ("FR", "75002", "Paris", "10 bis rue du Quatre-Septembre", "FR:75102_7930_00010_b"),
        ("FR", "75002", "Paris", "10b Rue du Quatre Septembre", "FR:75102_7930_00010_b"),
        ("FR", "75002", "Paris", "10 Rue du Quatre Septembre", "FR:75102_7930_00010"),
        ("FR", "75009", "Paris", "40 bd Haussmann", "FR:75109_4485_00040"),
        ("FR", "67670", "Waltenheim-sur-Zorn", "1 rue Principale", "FR:67516_0180_00001"),
        ("FR", "67350", "Uhlwiller", "24 rue de la Burgis Niederaltdorf", None),
        ("FR", "13190", "Allauch", "256 Traverse des Charmettes", "FR:13002_0597_00256"),
    ],
)
async def test_resolve(
    pg_env, seed_reference_addresses, country, postcode, locality, street_line, expected
):
    conn = await pg_env.connect()
    try:
        assert await resolver.resolve(conn, country, postcode, locality, street_line) == expected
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
            await conn.fetchval(
                "SELECT count(*) FROM mdm.ref_address WHERE country = 'CH' AND retired_at IS NULL"
            )
            == 12
        )
        assert await resolver.resolve(conn, "CH", "2947", "Charmoille", "Miserez 127") == (
            "CH:101086922"
        )
    finally:
        await conn.close()


async def test_street_alias_resolves_for_its_tenant_only(pg_env, seed_reference_addresses):
    tenant, other = uuid.uuid4(), uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute(
            "INSERT INTO mdm.street_alias (tenant_id, country, alias_key, ref_street_id, created_by)"
            " VALUES ($1, 'CH', 'STREET:RODANO', '10115978', 'steward')",
            tenant,
        )
        found = {}
        for current in (tenant, other):
            await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(current))
            found[current] = await resolver.resolve(
                conn, "CH", "1204", "Ginevra", "Via del Rodano 14"
            )
        assert found == {tenant: "CH:101456133", other: None}
    finally:
        await conn.close()
