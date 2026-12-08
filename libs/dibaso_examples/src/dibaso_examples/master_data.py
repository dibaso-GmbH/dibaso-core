from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from typing import Literal

from dibaso_address.resolver import resolve
from dibaso_common.errors import AppError
from dibaso_common.observability import current_request_id, current_trace_id, log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .match_scoring import (
    MatchConfig,
    route_match,
    score_address,
    score_name,
)
from .rust_hooks import ContactNormalization, PlaceAliasResolverPy, get_contact_normalizer

router = APIRouter(
    prefix="/v1/examples/master-data", tags=["examples", "master-data"]
)  # allowed-prefix-dup: disjoint endpoints under shared base


class ContactCreateRequest(BaseModel):
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    street_line: str = Field(min_length=1)
    postal_code: str = Field(min_length=1)
    city: str = Field(min_length=1)
    country_code: str = Field(min_length=2, max_length=2)


class ContactCreateResponse(BaseModel):
    outcome: Literal[
        "CREATED_NEW_PARTY_NEW_LOCATION",
        "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION",
        "POSSIBLE_DUPLICATE_REVIEW_REQUIRED",
        "EXISTING_MATCH_FOUND",
    ]
    party_id: str | None = None
    location_id: str | None = None
    existing_party_id: str | None = None
    message: str
    normalized_address: dict
    address_hash: str
    name_key: str
    normalizer_backend: str
    surname_norm: str | None = None
    given_names_norm: str | None = None
    surname_cologne: str | None = None
    request_id: str | None = None
    trace_id: str | None = None


@dataclass(slots=True)
class UpsertResult:
    outcome: str
    party_id: str | None
    location_id: str | None
    existing_party_id: str | None
    message: str
    normalized_address: dict
    address_hash: str
    name_key: str
    normalizer_backend: str
    surname_norm: str = ""
    given_names_norm: str = ""
    surname_cologne: str = ""
    # Match scoring evidence (populated on HITL_REVIEW and AUTO_MERGE)
    match_score: float | None = None
    match_routing: str | None = None
    name_score_detail: dict | None = None
    address_score_detail: dict | None = None


def _normalized_address_dict(norm: ContactNormalization) -> dict:
    return {
        "country_code": norm.country_code,
        "postal_code": norm.postal_code,
        "city": norm.city,
        "street_line": norm.street_line,
    }


# Module-level place alias cache (loaded once per process from DB)
_place_alias_cache: dict[str, str] | None = None


def _reset_place_alias_cache() -> None:
    """Reset the cached place aliases. Used by test fixtures to ensure isolation."""
    global _place_alias_cache
    _place_alias_cache = None


async def _load_place_aliases(conn: asyncpg.Connection) -> dict[str, str]:
    """Load place aliases from the semantic_place_alias table, cached."""
    global _place_alias_cache
    if _place_alias_cache is not None:
        return _place_alias_cache
    try:
        resolver = PlaceAliasResolverPy()
        await resolver.load_from_db(conn)
        _place_alias_cache = resolver.to_alias_dict()
    except Exception:
        _place_alias_cache = {}
    return _place_alias_cache


async def locate(
    conn: asyncpg.Connection, tenant_id: uuid.UUID, norm: ContactNormalization, street_line: str
) -> tuple[str | None, asyncpg.Record | None]:
    address_ref = await resolve(conn, norm.country_code, norm.postal_code, norm.city, street_line)
    # catalog: mdm.location/lookup_by_identity
    location = await conn.fetchrow(
        "SELECT location_id FROM mdm.location"
        " WHERE tenant_id = $1 AND (address_ref = $2 OR address_hash = $3)",
        tenant_id,
        address_ref,
        norm.address_hash,
    )
    return address_ref, location


@log_call("create_or_merge_contact")
async def create_or_merge_contact(
    conn: asyncpg.Connection,
    *,
    tenant_id: uuid.UUID,
    first_name: str,
    last_name: str,
    street_line: str,
    postal_code: str,
    city: str,
    country_code: str,
    match_config: dict | None = None,
) -> UpsertResult:
    # Load place aliases for city exonym resolution (cached per-call via the resolver)
    place_aliases = await _load_place_aliases(conn)
    norm = get_contact_normalizer().normalize(
        country_code=country_code,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        first_name=first_name,
        last_name=last_name,
        place_aliases=place_aliases,
    )
    normalized = _normalized_address_dict(norm)
    config = MatchConfig.from_dict(match_config)
    _, location = await locate(conn, tenant_id, norm, street_line)

    # Tier 1: Exact normalized match (full_name_key + location)
    # catalog: mdm.person/search_phonetic
    exact_match = await conn.fetchrow(
        """
        SELECT p.party_id, p.full_name_key,
               p.surname_norm, p.surname_cologne, p.given_name_tokens,
               l.city, l.postal_code, l.country_code,
               l.location_id
        FROM mdm.person p
        JOIN mdm.party_location pl ON pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id AND pl.valid_to IS NULL
        JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
        WHERE p.tenant_id = $1
          AND p.full_name_key = $2
          AND l.location_id = $3
        LIMIT 1
        """,
        tenant_id,
        norm.full_name_key,
        location["location_id"] if location else None,
    )
    if exact_match:
        return UpsertResult(
            outcome="EXISTING_MATCH_FOUND",
            party_id=str(exact_match["party_id"]),
            location_id=str(exact_match["location_id"]),
            existing_party_id=str(exact_match["party_id"]),
            message="Found an existing matching contact at the same normalized address.",
            normalized_address=normalized,
            address_hash=norm.address_hash,
            name_key=norm.full_name_key,
            normalizer_backend=norm.backend,
            surname_norm=norm.surname_norm,
            given_names_norm=norm.given_names_norm,
            surname_cologne=norm.surname_cologne,
        )

    # Tier 2: Phonetic shortlist — Cologne code equality
    # catalog: mdm.person/search_phonetic_extended
    candidates = await conn.fetch(
        """
        SELECT p.party_id, p.full_name_key, p.surname_norm, p.surname_cologne,
               p.given_name_tokens,
               l.city, l.postal_code, l.country_code,
               l.location_id
        FROM mdm.person p
        LEFT JOIN mdm.party_location pl ON pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id AND pl.valid_to IS NULL
        LEFT JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
        WHERE p.tenant_id = $1
          AND p.surname_cologne = $2
          AND p.party_id != ALL(ARRAY[]::uuid[])
        LIMIT 50
        """,
        tenant_id,
        norm.surname_cologne,
    )

    # Tier 3-5: Score each candidate and find best match
    best_result = None
    best_combined = 0.0

    input_given_tokens = [
        {"token": t.token, "is_initial": t.is_initial} for t in norm.given_name_tokens
    ]

    for cand in candidates:
        cand_given = json.loads(cand["given_name_tokens"] or "[]")

        name_sc = score_name(
            input_surname_cologne=norm.surname_cologne,
            input_given_tokens=input_given_tokens,
            candidate_surname_cologne=cand["surname_cologne"] or "",
            candidate_given_tokens=cand_given,
            input_surname_norm=norm.surname_norm,
            candidate_surname_norm=cand["surname_norm"] or "",
        )

        addr_sc = score_address(
            same_address=location is not None and cand["location_id"] == location["location_id"],
            input_city=norm.city,
            input_postal=norm.postal_code,
            input_country=norm.country_code,
            candidate_city=cand["city"] or "",
            candidate_postal=cand["postal_code"] or "",
            candidate_country=cand["country_code"] or "",
        )

        match = route_match(name_sc, addr_sc, config)

        if match.combined_score > best_combined:
            best_combined = match.combined_score
            best_result = (cand, match)

    # Route based on best match
    if best_result:
        cand, match = best_result
        _evidence = {
            "match_score": match.combined_score,
            "match_routing": match.routing,
            "name_score_detail": {
                "surname_score": match.name_score.surname_score,
                "given_name_factor": match.name_score.given_name_factor,
                "combined": match.name_score.combined,
            },
            "address_score_detail": {
                "score": match.address_score.score,
            },
        }
        if match.routing == "AUTO_MERGE":
            return UpsertResult(
                outcome="EXISTING_MATCH_FOUND",
                party_id=str(cand["party_id"]),
                location_id=str(cand["location_id"]) if cand["location_id"] else None,
                existing_party_id=str(cand["party_id"]),
                message=f"Auto-merged: combined score {match.combined_score:.2f} (name={match.name_score.score:.2f}, addr={match.address_score.score:.2f})",
                normalized_address=normalized,
                address_hash=norm.address_hash,
                name_key=norm.full_name_key,
                normalizer_backend=norm.backend,
                surname_norm=norm.surname_norm,
                given_names_norm=norm.given_names_norm,
                surname_cologne=norm.surname_cologne,
                **_evidence,
            )
        elif match.routing == "HITL_REVIEW":
            return UpsertResult(
                outcome="POSSIBLE_DUPLICATE_REVIEW_REQUIRED",
                party_id=None,
                location_id=None,
                existing_party_id=str(cand["party_id"]),
                message=f"Possible duplicate (score {match.combined_score:.2f}); review required.",
                normalized_address=normalized,
                address_hash=norm.address_hash,
                name_key=norm.full_name_key,
                normalizer_backend=norm.backend,
                surname_norm=norm.surname_norm,
                given_names_norm=norm.given_names_norm,
                surname_cologne=norm.surname_cologne,
                **_evidence,
            )

    # No match above min_similarity — create new
    if location:
        return await force_create_contact(
            conn,
            tenant_id=tenant_id,
            first_name=first_name,
            last_name=last_name,
            street_line=street_line,
            postal_code=postal_code,
            city=city,
            country_code=country_code,
            forced_outcome="CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION",
        )

    return await force_create_contact(
        conn,
        tenant_id=tenant_id,
        first_name=first_name,
        last_name=last_name,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        country_code=country_code,
        forced_outcome="CREATED_NEW_PARTY_NEW_LOCATION",
    )


@log_call("force_create_contact")
async def force_create_contact(
    conn: asyncpg.Connection,
    *,
    tenant_id: uuid.UUID,
    first_name: str,
    last_name: str,
    street_line: str,
    postal_code: str,
    city: str,
    country_code: str,
    forced_outcome: str = "CREATED_NEW_PARTY_NEW_LOCATION",
) -> UpsertResult:
    """Force creation of a new party, optionally linking to an existing location.

    This is used by the mock HITL example to resolve 'possible duplicate' prompts.
    """
    place_aliases = await _load_place_aliases(conn)
    norm = get_contact_normalizer().normalize(
        country_code=country_code,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        first_name=first_name,
        last_name=last_name,
        place_aliases=place_aliases,
    )
    normalized = _normalized_address_dict(norm)
    address_ref, location = await locate(conn, tenant_id, norm, street_line)

    party_id = uuid.uuid4()
    # WRITE — not catalog-managed
    await conn.execute(
        "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) VALUES ($1, $2, 'PERSON', $3)",
        tenant_id,
        party_id,
        forced_outcome,
    )
    # WRITE — not catalog-managed
    await conn.execute(
        """
        INSERT INTO mdm.person
            (tenant_id, party_id, first_name, last_name, full_name_key,
             phonetic_tokens, surname_norm, given_names_norm,
             given_name_tokens, surname_cologne, title)
        VALUES ($1, $2, $3, $4, $5, $6::text[], $7, $8, $9::jsonb, $10, $11)
        """,
        tenant_id,
        party_id,
        first_name,
        last_name,
        norm.full_name_key,
        list(norm.phonetic_tokens),
        norm.surname_norm,
        norm.given_names_norm,
        json.dumps(
            [{"token": t.token, "is_initial": t.is_initial} for t in norm.given_name_tokens]
        ),
        norm.surname_cologne,
        norm.title or None,
    )

    message: str
    location_id: uuid.UUID
    if location:
        location_id = location["location_id"]
        message = "Created a new contact and linked it to an existing normalized location."
        outcome = "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION"
    else:
        location_id = uuid.uuid4()
        # WRITE — not catalog-managed
        await conn.execute(
            """
            INSERT INTO mdm.location
                (tenant_id, location_id, country_code, postal_code, city, street_line,
                 normalized_json, address_hash, address_ref)
            VALUES
                ($1, $2, $3, $4, $5, $6, $7::jsonb, $8, $9)
            """,
            tenant_id,
            location_id,
            norm.country_code,
            norm.postal_code,
            norm.city,
            norm.street_line,
            json.dumps(normalized),
            norm.address_hash,
            address_ref,
        )
        message = "Created a new contact and a new normalized location."
        outcome = "CREATED_NEW_PARTY_NEW_LOCATION"

    # WRITE — not catalog-managed
    await conn.execute(
        "INSERT INTO mdm.party_location (tenant_id, party_id, location_id) VALUES ($1, $2, $3)",
        tenant_id,
        party_id,
        location_id,
    )

    return UpsertResult(
        outcome=outcome,
        party_id=str(party_id),
        location_id=str(location_id),
        existing_party_id=None,
        message=message,
        normalized_address=normalized,
        address_hash=norm.address_hash,
        name_key=norm.full_name_key,
        normalizer_backend=norm.backend,
        surname_norm=norm.surname_norm,
        given_names_norm=norm.given_names_norm,
        surname_cologne=norm.surname_cologne,
    )


# Pool is injected by the hosting app.
_pool = None


def set_pool(pool) -> None:
    global _pool
    _pool = pool


async def _rls_conn(ctx: SecurityContext):
    from dibaso_common.db.rls import rls_connection

    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")
    return rls_connection(_pool, ctx)


@router.post("/contacts", response_model=ContactCreateResponse)
@log_call("upsert_contact")
async def upsert_contact(
    body: ContactCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ContactCreateResponse:
    from dibaso_common.db.rls import rls_connection

    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")

    async with rls_connection(_pool, ctx) as conn:
        result = await create_or_merge_contact(
            conn,
            tenant_id=ctx.tenant_id,
            first_name=body.first_name,
            last_name=body.last_name,
            street_line=body.street_line,
            postal_code=body.postal_code,
            city=body.city,
            country_code=body.country_code,
        )

    return ContactCreateResponse(
        outcome=result.outcome,
        party_id=result.party_id,
        location_id=result.location_id,
        existing_party_id=result.existing_party_id,
        message=result.message,
        normalized_address=result.normalized_address,
        address_hash=result.address_hash,
        name_key=result.name_key,
        normalizer_backend=result.normalizer_backend,
        surname_norm=result.surname_norm or None,
        given_names_norm=result.given_names_norm or None,
        surname_cologne=result.surname_cologne or None,
        request_id=current_request_id(),
        trace_id=current_trace_id(),
    )
