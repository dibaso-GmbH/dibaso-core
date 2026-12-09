"""HITL chat example: create a contact from a chat message and hold possible duplicates for human review."""

import json
import re
import uuid
from typing import Literal

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import current_request_id, current_trace_id, log_call
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .master_data import create_or_merge_contact, force_create_contact

router = APIRouter(
    prefix="/v1/examples/master-data", tags=["examples", "master-data", "chat"]
)  # allowed-prefix-dup: disjoint endpoints under shared base

_pool = None
_CONTACT_RX = re.compile(
    r"create (?:a )?(?:new )?contact\s+"
    r"(?P<first_name>[A-Za-zÀ-ÿ\-]+)\s+"
    r"(?P<last_name>[A-Za-zÀ-ÿ\-]+),\s*"
    r"(?P<street_line>[^,]+),\s*"
    r"(?P<postal_code>\d{4,6})\s+"
    r"(?P<city>[^,]+),\s*"
    r"(?P<country_code>[A-Za-z]{2})",
    re.IGNORECASE,
)


def set_pool(pool) -> None:
    global _pool
    _pool = pool


def _connection(ctx: SecurityContext):
    if _pool is None:
        raise AppError("DB_NOT_READY")
    if ctx.tenant_id is None:
        raise AppError("AUTH_MISSING_TENANT")
    return rls_connection(_pool, ctx)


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


@router.post("/chat", response_model=ChatCreateResponse)
@log_call("chat_create_contact")
async def chat_create_contact(
    body: ChatCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    connection = _connection(ctx)
    m = _CONTACT_RX.search(body.message.strip())
    if not m:
        raise AppError("MASTER_DATA_INVALID_MESSAGE")
    contact = {k: v.strip() for k, v in m.groupdict().items()}
    response_id = uuid.uuid4()

    async with connection as conn:
        result = await create_or_merge_contact(conn, tenant_id=ctx.tenant_id, **contact)
        review = result.outcome == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED"
        if review:
            await conn.execute(
                """
                INSERT INTO workflow.hitl_request(tenant_id, response_id, status, payload, request_id, trace_id)
                VALUES (auth.current_tenant_id(), $1::uuid, 'PENDING', $2::jsonb, $3, $4)
                """,
                response_id,
                json.dumps(
                    {
                        "tenant_id": str(ctx.tenant_id),
                        **contact,
                        "existing_party_id": result.existing_party_id or "",
                        "kind": "master_data_contact_review",
                    }
                ),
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

    if review:
        return ChatCreateResponse(
            status="awaiting_user_confirmation",
            response_id=str(response_id),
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
        response_id=str(response_id),
        answer=result.message,
        evidence=[
            *evidence,
            {"type": "result", "outcome": result.outcome, "party_id": result.party_id},
        ],
        request_id=current_request_id(),
        trace_id=current_trace_id(),
    )


@router.post("/chat/resolve", response_model=ChatCreateResponse)
@log_call("chat_resolve_contact")
async def chat_resolve_contact(
    body: ChatResolveRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> ChatCreateResponse:
    async with _connection(ctx) as conn:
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

        payload = row["payload"]
        if isinstance(payload, str):
            payload = json.loads(payload)
        if not isinstance(payload, dict):
            raise AppError("HITL_INVALID_PAYLOAD")
        try:
            tenant_id = uuid.UUID(str(payload["tenant_id"]))
            contact = {k: str(payload[k]) for k in (*_CONTACT_RX.groupindex, "existing_party_id")}
        except Exception as exc:  # pragma: no cover
            raise AppError("HITL_CORRUPTED_PAYLOAD") from exc
        del contact["existing_party_id"]
        if ctx.tenant_id != tenant_id:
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
            tenant_id=tenant_id,
            **contact,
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


@router.get("/hitl/pending", response_model=list[HitlListItem])
@log_call("list_pending_hitl")
async def list_pending_hitl(
    ctx: SecurityContext = Depends(get_security_context),
) -> list[HitlListItem]:
    """Return all PENDING HITL requests for the current tenant."""
    async with _connection(ctx) as conn:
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
