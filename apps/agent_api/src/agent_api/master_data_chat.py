from __future__ import annotations

import json
import re
import uuid
from dataclasses import asdict, dataclass
from typing import Any, Literal

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import current_request_id, current_trace_id, log_call
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_examples.master_data import create_or_merge_contact, force_create_contact
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/examples/master-data", tags=["examples", "master-data", "chat"]
)  # allowed-prefix-dup: disjoint endpoints under shared base

_pool = None
_HITL_KIND = "master_data_contact_review"


@dataclass(slots=True)
class PendingReview:
    tenant_id: uuid.UUID
    first_name: str
    last_name: str
    street_line: str
    postal_code: str
    city: str
    country_code: str
    existing_party_id: str


def set_pool(pool) -> None:
    global _pool
    _pool = pool


class ChatCreateRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatCreateResponse(BaseModel):
    status: Literal["completed", "awaiting_user_confirmation"]
    response_id: str
    answer: str | None = None
    confirmation_required: dict | None = None
    evidence: list[dict] = Field(default_factory=list)
    request_id: str | None = None
    trace_id: str | None = None


class ChatResolveRequest(BaseModel):
    response_id: str
    decision: Literal["create_new_at_new_location", "cancel"]


_CONTACT_RX = re.compile(
    r"create (?:a )?(?:new )?contact\s+"
    r"(?P<first>[A-Za-zÀ-ÿ\-]+)\s+"
    r"(?P<last>[A-Za-zÀ-ÿ\-]+),\s*"
    r"(?P<street>[^,]+),\s*"
    r"(?P<postal>\d{4,6})\s+"
    r"(?P<city>[^,]+),\s*"
    r"(?P<country>[A-Za-z]{2})",
    re.IGNORECASE,
)


def _parse_contact_message(message: str) -> dict[str, str]:
    m = _CONTACT_RX.search(message.strip())
    if not m:
        raise AppError("MASTER_DATA_INVALID_MESSAGE")
    return {k: v.strip() for k, v in m.groupdict().items()}


def _pending_review_payload(review: PendingReview) -> dict[str, Any]:
    payload = asdict(review)
    payload["tenant_id"] = str(review.tenant_id)
    payload["kind"] = _HITL_KIND
    return payload


def _pending_review_from_payload(payload: Any) -> PendingReview:
    if isinstance(payload, str):
        payload = json.loads(payload)
    if not isinstance(payload, dict):
        raise AppError("HITL_INVALID_PAYLOAD")
    try:
        return PendingReview(
            tenant_id=uuid.UUID(str(payload["tenant_id"])),
            first_name=str(payload["first_name"]),
            last_name=str(payload["last_name"]),
            street_line=str(payload["street_line"]),
            postal_code=str(payload["postal_code"]),
            city=str(payload["city"]),
            country_code=str(payload["country_code"]),
            existing_party_id=str(payload["existing_party_id"]),
        )
    except Exception as exc:  # pragma: no cover - defensive programming for corrupted payloads
        raise AppError("HITL_CORRUPTED_PAYLOAD") from exc


@router.post("/chat", response_model=ChatCreateResponse)
@log_call("chat_create_contact")
async def chat_create_contact(
    body: ChatCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")

    parsed = _parse_contact_message(body.message)
    response_uuid = uuid.uuid4()
    response_id = str(response_uuid)

    async with rls_connection(_pool, ctx) as conn:
        result = await create_or_merge_contact(
            conn,
            tenant_id=ctx.tenant_id,
            first_name=parsed["first"],
            last_name=parsed["last"],
            street_line=parsed["street"],
            postal_code=parsed["postal"],
            city=parsed["city"],
            country_code=parsed["country"],
        )

        if result.outcome == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED":
            review = PendingReview(
                tenant_id=ctx.tenant_id,
                first_name=parsed["first"],
                last_name=parsed["last"],
                street_line=parsed["street"],
                postal_code=parsed["postal"],
                city=parsed["city"],
                country_code=parsed["country"],
                existing_party_id=result.existing_party_id or "",
            )
            # WRITE — not catalog-managed
            await conn.execute(
                """
                INSERT INTO workflow.hitl_request(tenant_id, response_id, status, payload, request_id, trace_id)
                VALUES (auth.current_tenant_id(), $1::uuid, 'PENDING', $2::jsonb, $3, $4)
                """,
                response_uuid,
                json.dumps(_pending_review_payload(review)),
                current_request_id(),
                current_trace_id(),
            )

    evidence = [
        {
            "type": "normalization",
            "address_hash": result.address_hash,
            "name_key": result.name_key,
            "normalizer_backend": result.normalizer_backend,
        }
    ]

    # Surface match scoring evidence when available
    if result.match_score is not None:
        evidence.append(
            {
                "type": "match_scoring",
                "match_score": result.match_score,
                "match_routing": result.match_routing,
                "name_score": result.name_score_detail,
                "address_score": result.address_score_detail,
            }
        )

    if result.outcome == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED":
        return ChatCreateResponse(
            status="awaiting_user_confirmation",
            response_id=response_id,
            answer=None,
            confirmation_required={
                "message": (
                    f"I found a similar person ({result.existing_party_id}) at a different address. "
                    "Should I create a new contact at the new address?"
                ),
                "options": ["create_new_at_new_location", "cancel"],
                "existing_party_id": result.existing_party_id,
            },
            evidence=evidence,
            request_id=current_request_id(),
            trace_id=current_trace_id(),
        )

    return ChatCreateResponse(
        status="completed",
        response_id=response_id,
        answer=result.message,
        evidence=evidence
        + [{"type": "result", "outcome": result.outcome, "party_id": result.party_id}],
        request_id=current_request_id(),
        trace_id=current_trace_id(),
    )


@router.post("/chat/resolve", response_model=ChatCreateResponse)
@log_call("chat_resolve_contact")
async def chat_resolve_contact(
    body: ChatResolveRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")

    async with rls_connection(_pool, ctx) as conn:
        # catalog: workflow.hitl_request/lookup_by_response_id
        row = await conn.fetchrow(
            """
            SELECT status, payload
            FROM workflow.hitl_request
            WHERE tenant_id = auth.current_tenant_id() AND response_id = $1::uuid
            """,
            body.response_id,
        )
        if row is None:
            raise AppError("HITL_NOT_FOUND")
        if row["status"] != "PENDING":
            raise AppError("HITL_ALREADY_RESOLVED")

        pending = _pending_review_from_payload(row["payload"])
        if ctx.tenant_id != pending.tenant_id:
            raise AppError("HITL_WRONG_TENANT")

        if body.decision == "cancel":
            await conn.execute(
                """
                UPDATE workflow.hitl_request
                SET status = 'REJECTED',
                    decided_by = auth.current_principal_id(),
                    decided_at = now(),
                    rejection_reason = 'Cancelled by user',
                    payload = jsonb_set(payload, '{decision}', to_jsonb($2::text), true)
                WHERE tenant_id = auth.current_tenant_id() AND response_id = $1::uuid
                """,
                body.response_id,
                body.decision,
            )
            return ChatCreateResponse(
                status="completed",
                response_id=body.response_id,
                answer="Cancelled. No contact was created.",
                evidence=[{"type": "hitl", "decision": "cancel"}],
                request_id=current_request_id(),
                trace_id=current_trace_id(),
            )

        result = await force_create_contact(
            conn,
            tenant_id=pending.tenant_id,
            first_name=pending.first_name,
            last_name=pending.last_name,
            street_line=pending.street_line,
            postal_code=pending.postal_code,
            city=pending.city,
            country_code=pending.country_code,
            forced_outcome="CREATED_NEW_PARTY_NEW_LOCATION",
        )
        await conn.execute(
            """
            UPDATE workflow.hitl_request
            SET status = 'APPROVED',
                decided_by = auth.current_principal_id(),
                decided_at = now(),
                payload = jsonb_set(payload, '{decision}', to_jsonb($2::text), true)
            WHERE tenant_id = auth.current_tenant_id() AND response_id = $1::uuid
            """,
            body.response_id,
            body.decision,
        )

    return ChatCreateResponse(
        status="completed",
        response_id=body.response_id,
        answer="Review resolved. Created a new contact at the new address.",
        evidence=[
            {"type": "hitl", "decision": "create_new_at_new_location"},
            {"type": "result", "outcome": result.outcome, "party_id": result.party_id},
        ],
        request_id=current_request_id(),
        trace_id=current_trace_id(),
    )


# ── HITL approval endpoints (used by UI shell task page and ApprovalDrawer) ──


class HitlListItem(BaseModel):
    response_id: str
    status: str
    payload: dict
    created_at: str


class HitlApproveRequest(BaseModel):
    responseId: str


class HitlRejectRequest(BaseModel):
    responseId: str
    reason: str = "Rejected from UI"


@router.get("/hitl/pending", response_model=list[HitlListItem])
@log_call("list_pending_hitl")
async def list_pending_hitl(
    ctx: SecurityContext = Depends(get_security_context),
) -> list[HitlListItem]:
    """Return all PENDING HITL requests for the current tenant."""
    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")

    async with rls_connection(_pool, ctx) as conn:
        # catalog: workflow.hitl_request/list_pending
        rows = await conn.fetch(
            """
            SELECT response_id, status, payload, created_at
            FROM workflow.hitl_request
            WHERE tenant_id = auth.current_tenant_id() AND status = 'PENDING'
            ORDER BY created_at DESC
            LIMIT 50
            """,
        )

    return [
        HitlListItem(
            response_id=str(r["response_id"]),
            status=r["status"],
            payload=json.loads(r["payload"]) if isinstance(r["payload"], str) else r["payload"],
            created_at=r["created_at"].isoformat(),
        )
        for r in rows
    ]


@router.post("/hitl/approve")
@log_call("approve_hitl")
async def approve_hitl(
    body: HitlApproveRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    """Approve a pending HITL request — creates the contact at the new location."""
    return await chat_resolve_contact(
        ChatResolveRequest(response_id=body.responseId, decision="create_new_at_new_location"),
        ctx,
    )


@router.post("/hitl/reject")
@log_call("reject_hitl")
async def reject_hitl(
    body: HitlRejectRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    """Reject a pending HITL request — cancels the contact creation."""
    return await chat_resolve_contact(
        ChatResolveRequest(response_id=body.responseId, decision="cancel"),
        ctx,
    )
