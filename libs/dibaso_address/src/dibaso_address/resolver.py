"""Resolve a postal address to its official reference: ``"<CC>:<ref_address_id>"`` or None.

Candidates share country, postcode (spaces ignored), one of the accepted house-number forms and
``street_key`` (or the street a steward-approved ``mdm.street_alias`` of the connection's tenant maps
that key to) and are not retired. Several
distinct addresses are narrowed first to those whose official street name equals the input, then
to those in the input locality; a narrowing that keeps nothing is skipped. Exactly one address
left resolves; none or several stay unresolved (the caller keeps the address hash).
"""

from __future__ import annotations

import asyncpg

from dibaso_address.street import canonical, split_street_line, street_key


def _narrow(rows: list[asyncpg.Record], field: str, value: str) -> list[asyncpg.Record]:
    return [r for r in rows if canonical(r[field]) == canonical(value)] or rows


async def resolve(
    conn: asyncpg.Connection, country: str, postcode: str, locality: str, street_line: str
) -> str | None:
    street, number = split_street_line(street_line)
    rows = await conn.fetch(
        """
        SELECT a.ref_address_id, a.locality, n.name
        FROM mdm.ref_address a
        JOIN mdm.ref_address_number h
          ON h.country = a.country AND h.ref_address_id = a.ref_address_id
        JOIN mdm.ref_street_name n ON n.country = a.country AND n.ref_street_id = a.ref_street_id
        WHERE a.country = $1 AND a.postcode = $2 AND h.house_number = $3
          AND (n.street_key = $4 OR a.ref_street_id IN (
                SELECT s.ref_street_id FROM mdm.street_alias s
                WHERE s.tenant_id = auth.current_tenant_id() AND s.country = $1
                  AND s.alias_key = $4))
          AND a.retired_at IS NULL
        """,
        country,
        postcode.replace(" ", ""),
        number,
        street_key(street),
    )
    ids = {
        r["ref_address_id"] for r in _narrow(_narrow(rows, "name", street), "locality", locality)
    }
    return f"{country}:{ids.pop()}" if len(ids) == 1 else None
