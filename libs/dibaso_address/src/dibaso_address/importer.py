"""Load one country's reference addresses from a ``Source`` into the global ``mdm.ref_*`` tables.

One transaction: COPY into temp tables, upsert every address once with the new ``load_id`` (a
source may list an address several times, BAN once per position), then mark
addresses of the country that the load did not carry as retired (never deleted: locations
reference them). Street names and house-number forms of the country are replaced with those of
this load, and the tables are analysed so the next resolve is planned on current statistics.
Parsing runs on a worker thread in batches so a full national file does not block the event loop.
"""

from __future__ import annotations

import asyncio
import itertools
from collections.abc import AsyncIterator, Iterator

import asyncpg

from dibaso_address.model import RefAddress
from dibaso_address.providers import PROVIDERS
from dibaso_address.sources import Source
from dibaso_address.street import street_key

_COLUMNS = (
    "ref_address_id",
    "ref_street_id",
    "street_names",
    "house_numbers",
    "postcode",
    "locality",
    "municipality_code",
    "status",
)


async def _records(addresses: Iterator[RefAddress]) -> AsyncIterator[tuple]:
    while batch := await asyncio.to_thread(list, itertools.islice(addresses, 10_000)):
        for a in batch:
            yield (
                a.ref_address_id,
                a.ref_street_id,
                list(a.street_names),
                list(a.house_numbers),
                a.postcode,
                a.locality,
                a.municipality_code,
                a.status,
            )


async def load(conn: asyncpg.Connection, country: str, source: Source) -> int:
    provider = PROVIDERS[country]
    async with conn.transaction():
        await conn.execute(
            """
            CREATE TEMP TABLE _ref_address (
                ref_address_id text, ref_street_id text, street_names text[], house_numbers text[],
                postcode text, locality text, municipality_code text, status text
            ) ON COMMIT DROP;
            CREATE TEMP TABLE _ref_street_name (ref_street_id text, name text, street_key text)
                ON COMMIT DROP;
            """
        )
        await conn.copy_records_to_table(
            "_ref_address",
            records=_records(provider.parse(source.path)),
            columns=_COLUMNS,
        )
        streets = await conn.fetch(
            "SELECT DISTINCT ref_street_id, unnest(street_names) AS name FROM _ref_address"
        )
        await conn.copy_records_to_table(
            "_ref_street_name",
            records=[(s["ref_street_id"], s["name"], street_key(s["name"])) for s in streets],
        )
        load_id = await conn.fetchval(
            """
            INSERT INTO mdm.ref_address_load
                (country, source_kind, source, licence, address_count, retired_count)
            VALUES ($1, $2, $3, $4, 0, 0)
            RETURNING load_id
            """,
            country,
            source.kind,
            source.location,
            provider.licence(source.path),
        )
        upserted = await conn.execute(
            """
            INSERT INTO mdm.ref_address (country, ref_address_id, ref_street_id, house_number,
                postcode, locality, municipality_code, status, load_id)
            SELECT DISTINCT ON (ref_address_id) $1, ref_address_id, ref_street_id,
                house_numbers[1], postcode, locality, municipality_code, status, $2
            FROM _ref_address
            ORDER BY ref_address_id
            ON CONFLICT (country, ref_address_id) DO UPDATE SET
                ref_street_id = EXCLUDED.ref_street_id,
                house_number = EXCLUDED.house_number,
                postcode = EXCLUDED.postcode,
                locality = EXCLUDED.locality,
                municipality_code = EXCLUDED.municipality_code,
                status = EXCLUDED.status,
                retired_at = NULL,
                load_id = EXCLUDED.load_id
            """,
            country,
            load_id,
        )
        retired = await conn.execute(
            """
            UPDATE mdm.ref_address SET retired_at = now()
            WHERE country = $1 AND retired_at IS NULL AND load_id <> $2
            """,
            country,
            load_id,
        )
        await conn.execute(
            "UPDATE mdm.ref_address_load SET address_count = $2, retired_count = $3"
            " WHERE load_id = $1",
            load_id,
            int(upserted.split()[2]),
            int(retired.split()[1]),
        )
        await conn.execute("DELETE FROM mdm.ref_address_number WHERE country = $1", country)
        await conn.execute(
            """
            INSERT INTO mdm.ref_address_number (country, ref_address_id, house_number)
            SELECT DISTINCT $1, ref_address_id, unnest(house_numbers) FROM _ref_address
            """,
            country,
        )
        await conn.execute("DELETE FROM mdm.ref_street_name WHERE country = $1", country)
        await conn.execute(
            """
            INSERT INTO mdm.ref_street_name (country, ref_street_id, name, street_key)
            SELECT $1, ref_street_id, name, street_key FROM _ref_street_name
            """,
            country,
        )
        await conn.execute("ANALYZE mdm.ref_address, mdm.ref_street_name, mdm.ref_address_number")
    return load_id
