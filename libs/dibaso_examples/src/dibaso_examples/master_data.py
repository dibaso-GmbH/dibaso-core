"""Master-data contact example: normalize, score against existing persons, then merge, flag for review or create.

After each reference address load, ``backfill_address_refs`` gives locations their official
``address_ref`` or opens a steward review (workflow ``address-ref-review``), which the system step
``apply_address_ref_review`` applies once approved. With ``DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE``
set, it then starts ``street-alias-review`` runs for locations that still resolve to nothing: an AI
step proposes one official street of the postcode, ``check_street_alias_proposal`` keeps only a
listed candidate, a steward approves, and ``apply_street_alias`` stores the alias for the next backfill.
"""

import json
import uuid
from dataclasses import dataclass, replace
from typing import Literal

from dibaso_address.resolver import resolve
from dibaso_address.street import split_street_line, street_key
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import current_request_id, current_trace_id, log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_int
from dibaso_composition.registry import default_examples_dir
from dibaso_composition.workflow_definitions import ensure_core_workflow_definition
from dibaso_party.scoring import MatchConfig, route_match, score_address, score_name
from dibaso_workflows.launcher import start_workflow_run
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .rust_hooks import ContactNormalization, PlaceAliasResolverPy, get_contact_normalizer

router = APIRouter(
    prefix="/v1/examples/master-data", tags=["examples", "master-data"]
)  # allowed-prefix-dup: disjoint endpoints under shared base

_pool = None
_place_alias_cache: dict[str, str] | None = None
_REVIEW_SLUG = "address-ref-review"
_ALIAS_SLUG = "street-alias-review"
_MAX_ALIAS_CANDIDATES = 200
_BACKFILL = SecurityContext(
    subject="address-ref-backfill",
    tenant_id=None,
    principal_id=None,
    principal_type="AGENT",
    roles=frozenset({"agent_identity"}),
    claims={},
)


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
    match_score: float | None = None
    match_routing: str | None = None
    name_score_detail: dict | None = None
    address_score_detail: dict | None = None


def set_pool(pool) -> None:
    global _pool
    _pool = pool


def _reset_place_alias_cache() -> None:
    global _place_alias_cache
    _place_alias_cache = None


async def _normalize(
    conn: asyncpg.Connection,
    *,
    first_name: str,
    last_name: str,
    street_line: str,
    postal_code: str,
    city: str,
    country_code: str,
) -> ContactNormalization:
    global _place_alias_cache
    if _place_alias_cache is None:
        try:
            resolver = PlaceAliasResolverPy()
            await resolver.load_from_db(conn)
            _place_alias_cache = resolver.to_alias_dict()
        except Exception:
            _place_alias_cache = {}
    return get_contact_normalizer().normalize(
        country_code=country_code,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        first_name=first_name,
        last_name=last_name,
        place_aliases=_place_alias_cache,
    )


def _result_fields(norm: ContactNormalization) -> dict:
    return {
        "normalized_address": {
            "country_code": norm.country_code,
            "postal_code": norm.postal_code,
            "city": norm.city,
            "street_line": norm.street_line,
        },
        "address_hash": norm.address_hash,
        "name_key": norm.full_name_key,
        "normalizer_backend": norm.backend,
        "surname_norm": norm.surname_norm,
        "given_names_norm": norm.given_names_norm,
        "surname_cologne": norm.surname_cologne,
    }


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
) -> UpsertResult:
    contact = {
        "first_name": first_name,
        "last_name": last_name,
        "street_line": street_line,
        "postal_code": postal_code,
        "city": city,
        "country_code": country_code,
    }
    norm = await _normalize(conn, **contact)
    fields = _result_fields(norm)
    _, location = await locate(conn, tenant_id, norm, street_line)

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
            **fields,
        )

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

    config = MatchConfig.from_dict(None)
    input_given_tokens = [
        {"token": t.token, "is_initial": t.is_initial} for t in norm.given_name_tokens
    ]
    scored = (
        (
            cand,
            route_match(
                score_name(
                    input_surname_cologne=norm.surname_cologne,
                    input_given_tokens=input_given_tokens,
                    candidate_surname_cologne=cand["surname_cologne"] or "",
                    candidate_given_tokens=json.loads(cand["given_name_tokens"] or "[]"),
                    input_surname_norm=norm.surname_norm,
                    candidate_surname_norm=cand["surname_norm"] or "",
                ),
                score_address(
                    same_address=location is not None
                    and cand["location_id"] == location["location_id"],
                    input_city=norm.city,
                    input_postal=norm.postal_code,
                    input_country=norm.country_code,
                    candidate_city=cand["city"] or "",
                    candidate_postal=cand["postal_code"] or "",
                    candidate_country=cand["country_code"] or "",
                ),
                config,
            ),
        )
        for cand in candidates
    )
    best = max(
        ((c, m) for c, m in scored if m.combined_score > 0.0),
        key=lambda cm: cm[1].combined_score,
        default=None,
    )
    if best:
        cand, match = best
        evidence = {
            "match_score": match.combined_score,
            "match_routing": match.routing,
            "name_score_detail": {
                "surname_score": match.name_score.surname_score,
                "given_name_factor": match.name_score.given_name_factor,
                "combined": match.name_score.combined,
            },
            "address_score_detail": {"score": match.address_score.score},
        }
        if match.routing == "AUTO_MERGE":
            return UpsertResult(
                outcome="EXISTING_MATCH_FOUND",
                party_id=str(cand["party_id"]),
                location_id=str(cand["location_id"]) if cand["location_id"] else None,
                existing_party_id=str(cand["party_id"]),
                message=f"Auto-merged: combined score {match.combined_score:.2f} (name={match.name_score.score:.2f}, addr={match.address_score.score:.2f})",
                **fields,
                **evidence,
            )
        if match.routing == "HITL_REVIEW":
            return UpsertResult(
                outcome="POSSIBLE_DUPLICATE_REVIEW_REQUIRED",
                party_id=None,
                location_id=None,
                existing_party_id=str(cand["party_id"]),
                message=f"Possible duplicate (score {match.combined_score:.2f}); review required.",
                **fields,
                **evidence,
            )

    return await force_create_contact(
        conn,
        tenant_id=tenant_id,
        **contact,
        forced_outcome="CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION"
        if location
        else "CREATED_NEW_PARTY_NEW_LOCATION",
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
    """Create a new party (dedupe_status=forced_outcome), linking an existing location when one matches."""
    norm = await _normalize(
        conn,
        first_name=first_name,
        last_name=last_name,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        country_code=country_code,
    )
    fields = _result_fields(norm)
    address_ref, location = await locate(conn, tenant_id, norm, street_line)

    party_id = uuid.uuid4()
    await conn.execute(
        "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) VALUES ($1, $2, 'PERSON', $3)",
        tenant_id,
        party_id,
        forced_outcome,
    )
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

    if location:
        location_id = location["location_id"]
        message = "Created a new contact and linked it to an existing normalized location."
        outcome = "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION"
    else:
        location_id = uuid.uuid4()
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
            json.dumps(fields["normalized_address"]),
            norm.address_hash,
            address_ref,
        )
        message = "Created a new contact and a new normalized location."
        outcome = "CREATED_NEW_PARTY_NEW_LOCATION"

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
        **fields,
    )


@log_call("backfill_address_refs")
async def backfill_address_refs(pool: asyncpg.Pool) -> None:
    """Resolve locations without a live ref once per newer reference load of their country.

    A free ref is written; a ref held by another location opens a "merge" review, a retired ref a
    "replace" or "clear" review, at most one per location, action and ref.
    """
    proposals = get_int("DIBASO_ADDRESS_ALIAS_PROPOSALS_PER_CYCLE", 0)
    async with rls_connection(pool, _BACKFILL) as conn:
        tenants = await conn.fetch("SELECT DISTINCT tenant_id FROM mdm.location")
    for tenant in tenants:
        ctx = replace(_BACKFILL, tenant_id=tenant["tenant_id"])
        after = str(uuid.UUID(int=0))
        while True:
            async with rls_connection(pool, ctx) as conn:
                batch = await conn.fetch(
                    """
                    SELECT l.location_id::text AS location_id, l.country_code, l.postal_code,
                           l.city, l.street_line, l.address_ref
                    FROM mdm.location l
                    JOIN (SELECT country, max(as_of) AS as_of FROM mdm.ref_address_load
                          GROUP BY country) ld ON ld.country = l.country_code
                    LEFT JOIN mdm.ref_address a
                      ON a.country = ld.country AND a.ref_address_id = substr(l.address_ref, 4)
                    WHERE l.tenant_id = $1 AND l.location_id > $2::uuid
                      AND (l.address_ref IS NULL OR a.retired_at IS NOT NULL)
                      AND (l.address_ref_checked_at IS NULL OR l.address_ref_checked_at < ld.as_of)
                    ORDER BY l.location_id LIMIT 500
                    """,
                    ctx.tenant_id,
                    after,
                )
            if not batch:
                break
            after = batch[-1]["location_id"]
            for location in map(dict, batch):
                current = location["address_ref"]
                async with rls_connection(pool, ctx) as conn:
                    ref = await resolve(
                        conn,
                        location["country_code"],
                        location["postal_code"],
                        location["city"],
                        location["street_line"],
                    )
                    survivor = ref and await conn.fetchrow(
                        """
                        SELECT location_id::text AS location_id, country_code, postal_code,
                               city, street_line, address_ref
                        FROM mdm.location WHERE tenant_id = $1 AND address_ref = $2
                        """,
                        ctx.tenant_id,
                        ref,
                    )
                if survivor:
                    action = "merge"
                elif current:
                    action = "replace" if ref else "clear"
                else:
                    action = None
                if action:
                    await ensure_core_workflow_definition(
                        pool,
                        ctx,
                        slug=_REVIEW_SLUG,
                        definition_yaml=(
                            default_examples_dir() / "workflows" / "address_ref_review.yaml"
                        ).read_text(encoding="utf-8"),
                    )
                    await start_workflow_run(
                        pool,
                        ctx,
                        slug=_REVIEW_SLUG,
                        input_json={
                            "action": action,
                            "address_ref": ref,
                            "location": location,
                            "survivor": survivor and dict(survivor),
                        },
                        trigger_kind="SYSTEM",
                        idempotency_key=f"{_REVIEW_SLUG}:{ctx.tenant_id}:"
                        f"{location['location_id']}:{action}:{ref or current}",
                        platform=True,
                    )
                async with rls_connection(pool, ctx) as conn:
                    await conn.execute(
                        """
                        UPDATE mdm.location SET address_ref = COALESCE(address_ref, $3),
                               address_ref_checked_at = now()
                        WHERE tenant_id = $1 AND location_id = $2::uuid
                        """,
                        ctx.tenant_id,
                        location["location_id"],
                        None if action else ref,
                    )
        if proposals:
            await _propose_street_aliases(pool, ctx, proposals)


async def _propose_street_aliases(pool: asyncpg.Pool, ctx: SecurityContext, limit: int) -> None:
    """Start up to ``limit`` new street-alias reviews for the tenant's locations unresolved since the latest load.

    A location that resolves now (it waits in a merge review) or whose postcode has no or more than
    ``_MAX_ALIAS_CANDIDATES`` official street names is skipped; one run per postcode, alias key and load.
    """
    definition_yaml = (default_examples_dir() / "workflows" / "street_alias_review.yaml").read_text(
        encoding="utf-8"
    )
    started = 0
    async with rls_connection(pool, ctx) as conn:
        unresolved = conn.cursor(
            """
            SELECT l.country_code, l.postal_code, l.city, l.street_line, ld.as_of
            FROM mdm.location l
            JOIN (SELECT country, max(as_of) AS as_of FROM mdm.ref_address_load
                  GROUP BY country) ld ON ld.country = l.country_code
            WHERE l.tenant_id = $1 AND l.address_ref IS NULL
              AND l.address_ref_checked_at >= ld.as_of
            ORDER BY l.location_id
            """,
            ctx.tenant_id,
        )
        async for location in unresolved:
            country, postcode, city, street_line, as_of = location.values()
            async with rls_connection(pool, ctx) as lookup:
                if await resolve(lookup, country, postcode, city, street_line):
                    continue
                candidates = await lookup.fetch(
                    """
                    SELECT DISTINCT a.ref_street_id, n.name
                    FROM mdm.ref_address a
                    JOIN mdm.ref_street_name n
                      ON n.country = a.country AND n.ref_street_id = a.ref_street_id
                    WHERE a.country = $1 AND a.postcode = $2 AND a.retired_at IS NULL
                    ORDER BY a.ref_street_id, n.name LIMIT $3
                    """,
                    country,
                    postcode.replace(" ", ""),
                    _MAX_ALIAS_CANDIDATES + 1,
                )
            if not candidates or len(candidates) > _MAX_ALIAS_CANDIDATES:
                continue
            alias_key = street_key(split_street_line(street_line)[0])
            await ensure_core_workflow_definition(
                pool, ctx, slug=_ALIAS_SLUG, definition_yaml=definition_yaml
            )
            run = await start_workflow_run(
                pool,
                ctx,
                slug=_ALIAS_SLUG,
                input_json={
                    "country": country,
                    "postcode": postcode,
                    "locality": city,
                    "street_line": street_line,
                    "alias_key": alias_key,
                    "candidates": [dict(c) for c in candidates],
                },
                trigger_kind="SYSTEM",
                idempotency_key=f"{_ALIAS_SLUG}:{ctx.tenant_id}:{country}:{postcode}:{alias_key}:"
                f"{as_of.isoformat()}",
                platform=True,
            )
            started += not run.reused
            if started == limit:
                break


@log_call("check_street_alias_proposal")
async def check_street_alias_proposal(
    *, task_input: dict, pool: asyncpg.Pool, ctx: SecurityContext
) -> dict:
    """System step: the AI proposal is valid only if it names one of the run's candidate streets."""
    proposal = task_input["upstream"]["propose"]["structured"]
    names = [
        c["name"]
        for c in task_input["run_input"]["candidates"]
        if c["ref_street_id"] == proposal["ref_street_id"]
    ]
    return {
        "valid": bool(names),
        "ref_street_id": proposal["ref_street_id"],
        "street_names": names,
        "reason": proposal["reason"],
    }


@log_call("apply_street_alias")
async def apply_street_alias(*, task_input: dict, pool: asyncpg.Pool, ctx: SecurityContext) -> dict:
    """System step: store the approved alias and queue the tenant's unresolved locations of its country for the next backfill."""
    alias = task_input["run_input"]
    ref_street_id = task_input["upstream"]["check"]["ref_street_id"]
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO mdm.street_alias (tenant_id, country, alias_key, ref_street_id, created_by)
            VALUES ($1, $2, $3, $4, $5) ON CONFLICT DO NOTHING
            """,
            ctx.tenant_id,
            alias["country"],
            alias["alias_key"],
            ref_street_id,
            task_input["upstream"]["review"]["decided_by"],
        )
        await conn.execute(
            "UPDATE mdm.location SET address_ref_checked_at = NULL"
            " WHERE tenant_id = $1 AND country_code = $2 AND address_ref IS NULL",
            ctx.tenant_id,
            alias["country"],
        )
    return {"alias_key": alias["alias_key"], "ref_street_id": ref_street_id}


@log_call("apply_address_ref_review")
async def apply_address_ref_review(
    *, task_input: dict, pool: asyncpg.Pool, ctx: SecurityContext
) -> dict:
    """System step: apply an approved address-ref review in one transaction of its tenant."""
    review = task_input["run_input"]
    location_id = review["location"]["location_id"]
    async with rls_connection(pool, ctx) as conn:
        if review["action"] == "merge":
            await conn.execute(
                """
                INSERT INTO mdm.party_location (tenant_id, party_id, location_id, valid_from, valid_to)
                SELECT tenant_id, party_id, $3::uuid, valid_from, valid_to FROM mdm.party_location
                WHERE tenant_id = $1 AND location_id = $2::uuid
                ON CONFLICT DO NOTHING
                """,
                ctx.tenant_id,
                location_id,
                review["survivor"]["location_id"],
            )
            status = await conn.execute(
                "DELETE FROM mdm.location WHERE tenant_id = $1 AND location_id = $2::uuid",
                ctx.tenant_id,
                location_id,
            )
        else:
            try:
                status = await conn.execute(
                    "UPDATE mdm.location SET address_ref = $3"
                    " WHERE tenant_id = $1 AND location_id = $2::uuid",
                    ctx.tenant_id,
                    location_id,
                    review["address_ref"],
                )
            except asyncpg.UniqueViolationError as exc:
                raise AppError(
                    "MASTER_DATA_ADDRESS_REF_CONFLICT", meta={"address_ref": review["address_ref"]}
                ) from exc
        if status.endswith(" 0"):
            raise AppError("MASTER_DATA_NOT_FOUND")
    return {"applied": review["action"]}


@router.post("/contacts", response_model=ContactCreateResponse)
@log_call("upsert_contact")
async def upsert_contact(
    body: ContactCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ContactCreateResponse:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")
    async with rls_connection(_pool, ctx) as conn:
        result = await create_or_merge_contact(conn, tenant_id=ctx.tenant_id, **body.model_dump())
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
