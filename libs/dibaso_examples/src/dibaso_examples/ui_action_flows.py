from __future__ import annotations

import uuid
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import (
    current_request_context,
    log_call,
    start_named_span,
    write_audit_event,
)
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends
from pydantic import BaseModel

router = APIRouter(
    prefix="/v1", tags=["ui-actions"]
)  # allowed-prefix-dup: disjoint endpoints under shared base

_pool: asyncpg.Pool | None = None


def set_pool(pool: asyncpg.Pool) -> None:
    global _pool
    _pool = pool


async def _require_pool() -> asyncpg.Pool:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


class OmnibarExecuteRequest(BaseModel):
    query: str
    context: dict[str, Any] | None = None


class ReportJobCreate(BaseModel):
    reportKey: str
    params: dict[str, Any] | None = None


class HitlDecision(BaseModel):
    responseId: str
    reason: str | None = None


@router.post("/ui/omnibar/execute")
@log_call("omnibar_execute")
async def omnibar_execute(
    body: OmnibarExecuteRequest, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    q = body.query.strip().lower()
    with start_named_span("tool.omnibar_execute", attributes={"ui.action": "omnibar_execute"}):
        if "report" in q or "receivables" in q or "aging" in q:
            return {
                "mode": "report",
                "payload": {"reportKey": "overdue_receivables_by_customer_group", "params": {}},
            }
        if "release" in q or "approve" in q:
            rid = str(uuid.uuid4())
            pool = await _require_pool()
            rc = current_request_context()
            async with rls_connection(pool, ctx) as conn:
                # WRITE — not catalog-managed
                await conn.execute(
                    """
                    INSERT INTO workflow.hitl_request(tenant_id, response_id, status, payload, request_id, trace_id)
                    VALUES (auth.current_tenant_id(), $1::uuid, 'PENDING', $2::jsonb, $3, $4)
                    """,
                    rid,
                    '{"message":"Approval required"}',
                    rc.request_id if rc else None,
                    rc.trace_id if rc else None,
                )
                if ctx.tenant_id:
                    await write_audit_event(
                        conn,
                        tenant_id=ctx.tenant_id,
                        principal_id=ctx.principal_id,
                        actor_type=ctx.principal_type,
                        event_type="ui.hitl_request.created",
                        object_type="hitl_request",
                        object_id=rid,
                        payload={"query": body.query},
                    )
            return {
                "mode": "hitl",
                "payload": {
                    "responseId": rid,
                    "message": "Approval required",
                    "status": "awaiting_user_confirmation",
                },
            }
        return {"mode": "chat", "payload": {"message": body.query, "context": body.context or {}}}


@router.post("/report-jobs")
@log_call("create_report_job")
async def create_report_job(
    body: ReportJobCreate, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    pool = await _require_pool()
    job_id = uuid.uuid4()
    rc = current_request_context()
    async with rls_connection(pool, ctx) as conn:
        # WRITE — not catalog-managed
        await conn.execute(
            """
            INSERT INTO workflow.report_job(tenant_id, job_id, report_key, status, requested_by, params, request_id, trace_id)
            VALUES (auth.current_tenant_id(), $1::uuid, $2, 'QUEUED', auth.current_principal_id(), $3::jsonb, $4, $5)
            """,
            job_id,
            body.reportKey,
            body.model_dump_json(),
            rc.request_id if rc else None,
            rc.trace_id if rc else None,
        )
        if ctx.tenant_id:
            await write_audit_event(
                conn,
                tenant_id=ctx.tenant_id,
                principal_id=ctx.principal_id,
                actor_type=ctx.principal_type,
                event_type="ui.report_job.created",
                object_type="report_job",
                object_id=str(job_id),
                payload={"reportKey": body.reportKey},
            )
    return {"jobId": str(job_id), "status": "QUEUED"}


@router.get("/report-jobs/{job_id}")
@log_call("get_report_job")
async def get_report_job(
    job_id: str, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        # catalog: workflow.report_job/lookup_by_job_id
        row = await conn.fetchrow(
            """
            SELECT job_id::text AS job_id, report_key, status, artifact_id, request_id, trace_id
            FROM workflow.report_job
            WHERE tenant_id = auth.current_tenant_id() AND job_id = $1::uuid
            """,
            job_id,
        )
    if not row:
        raise AppError("MASTER_DATA_REPORT_NOT_FOUND")
    return {
        "jobId": row["job_id"],
        "status": row["status"],
        "artifact": {"artifactId": row["artifact_id"]} if row["artifact_id"] else None,
        "requestId": row["request_id"],
        "traceId": row["trace_id"],
    }


@router.post("/hitl/approve")
@log_call("hitl_approve")
async def hitl_approve(
    body: HitlDecision, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        # WRITE — not catalog-managed
        updated = await conn.fetchrow(
            """
            UPDATE workflow.hitl_request
            SET status = 'APPROVED', decided_by = auth.current_principal_id(), decided_at = now()
            WHERE tenant_id = auth.current_tenant_id() AND response_id = $1::uuid
            RETURNING response_id::text AS response_id, status
            """,
            body.responseId,
        )
        if updated and ctx.tenant_id:
            await write_audit_event(
                conn,
                tenant_id=ctx.tenant_id,
                principal_id=ctx.principal_id,
                actor_type=ctx.principal_type,
                event_type="ui.hitl_request.approved",
                object_type="hitl_request",
                object_id=body.responseId,
                payload={},
            )
    if not updated:
        raise AppError("HITL_NOT_FOUND")
    return {"responseId": updated["response_id"], "status": updated["status"]}


@router.post("/hitl/reject")
@log_call("hitl_reject")
async def hitl_reject(
    body: HitlDecision, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        # WRITE — not catalog-managed
        updated = await conn.fetchrow(
            """
            UPDATE workflow.hitl_request
            SET status = 'REJECTED', decided_by = auth.current_principal_id(), decided_at = now(), rejection_reason = $2
            WHERE tenant_id = auth.current_tenant_id() AND response_id = $1::uuid
            RETURNING response_id::text AS response_id, status
            """,
            body.responseId,
            body.reason,
        )
        if updated and ctx.tenant_id:
            await write_audit_event(
                conn,
                tenant_id=ctx.tenant_id,
                principal_id=ctx.principal_id,
                actor_type=ctx.principal_type,
                event_type="ui.hitl_request.rejected",
                object_type="hitl_request",
                object_id=body.responseId,
                payload={"reason": body.reason},
            )
    if not updated:
        raise AppError("HITL_NOT_FOUND")
    return {"responseId": updated["response_id"], "status": updated["status"]}
