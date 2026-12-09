"""Organizations in mdm: ranked match candidates for a name, VAT ID and address, and the creation of a new one with its role and location."""

import json
import uuid
from typing import Any

from dibaso_address.resolver import resolve

from .scoring import Organization, score_organization
from .text import address_hash, canonical_token, organization_key, vat_key


async def find_organizations(
    conn: Any,
    tenant_id: uuid.UUID,
    *,
    name: str,
    vat_id: str | None,
    street_line: str,
    postcode: str,
    city: str,
    country: str,
) -> list[dict[str, Any]]:
    """The tenant's organizations routed MATCH or REVIEW against the query, best first, one entry per party."""
    query = Organization(
        name_key=organization_key(name),
        vat_id=vat_key(vat_id),
        country=country,
        postcode=postcode,
        city=city,
        address_ref=await resolve(conn, country, postcode, city, street_line),
    )
    rows = await conn.fetch(
        """
        SELECT o.party_id::text AS party_id, o.legal_name, o.legal_name_key, o.vat_number,
               l.country_code, l.postal_code, l.city, l.address_ref
        FROM mdm.organization o
        LEFT JOIN mdm.party_location pl
          ON pl.tenant_id = o.tenant_id AND pl.party_id = o.party_id AND pl.valid_to IS NULL
        LEFT JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
        WHERE o.tenant_id = $1
          AND (o.legal_name_key % $2
               OR ($3 <> '' AND upper(regexp_replace(o.vat_number, '[^A-Za-z0-9]', '', 'g')) = $3)
               OR l.address_ref = $4)
        LIMIT 50
        """,
        tenant_id,
        query.name_key,
        query.vat_id,
        query.address_ref,
    )
    best: dict[str, dict[str, Any]] = {}
    for row in rows:
        match = score_organization(
            query,
            Organization(
                name_key=row["legal_name_key"],
                vat_id=vat_key(row["vat_number"]),
                country=row["country_code"] or "",
                postcode=row["postal_code"] or "",
                city=row["city"] or "",
                address_ref=row["address_ref"],
            ),
        )
        if match.routing != "NONE" and match.score > best.get(row["party_id"], {}).get("score", -1):
            best[row["party_id"]] = {
                "party_id": row["party_id"],
                "legal_name": row["legal_name"],
                "vat_id": row["vat_number"],
                "routing": match.routing,
                "score": round(match.score, 3),
                "reason": match.reason,
            }
    return sorted(best.values(), key=lambda c: (c["routing"] != "MATCH", -c["score"]))


async def create_organization(
    conn: Any,
    tenant_id: uuid.UUID,
    *,
    name: str,
    vat_id: str | None,
    street_line: str,
    postcode: str,
    city: str,
    country: str,
    role_code: str,
) -> str:
    """Create an organization with its role and link it to the location of its address, reusing a stored location of the same address."""
    party_id = uuid.uuid4()
    await conn.execute(
        "INSERT INTO mdm.party (tenant_id, party_id, party_type) VALUES ($1, $2, 'ORGANIZATION')",
        tenant_id,
        party_id,
    )
    await conn.execute(
        "INSERT INTO mdm.organization (tenant_id, party_id, legal_name, legal_name_key, vat_number)"
        " VALUES ($1, $2, $3, $4, $5)",
        tenant_id,
        party_id,
        name,
        organization_key(name),
        vat_id,
    )
    await conn.execute(
        "INSERT INTO mdm.party_role (tenant_id, party_id, role_code) VALUES ($1, $2, $3)",
        tenant_id,
        party_id,
        role_code,
    )
    normalized = {
        "country_code": canonical_token(country),
        "postal_code": canonical_token(postcode),
        "city": canonical_token(city),
        "street_line": canonical_token(street_line),
    }
    address_ref = await resolve(conn, country, postcode, city, street_line)
    digest = address_hash(*normalized.values())
    location_id = await conn.fetchval(
        "SELECT location_id FROM mdm.location"
        " WHERE tenant_id = $1 AND (address_ref = $2 OR address_hash = $3) LIMIT 1",
        tenant_id,
        address_ref,
        digest,
    )
    if location_id is None:
        location_id = uuid.uuid4()
        await conn.execute(
            """
            INSERT INTO mdm.location
                (tenant_id, location_id, country_code, postal_code, city, street_line,
                 normalized_json, address_hash, address_ref)
            VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8, $9)
            """,
            tenant_id,
            location_id,
            *normalized.values(),
            json.dumps(normalized),
            digest,
            address_ref,
        )
    await conn.execute(
        "INSERT INTO mdm.party_location (tenant_id, party_id, location_id) VALUES ($1, $2, $3)",
        tenant_id,
        party_id,
        location_id,
    )
    return str(party_id)
