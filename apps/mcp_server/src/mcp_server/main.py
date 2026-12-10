"""MCP server: master-data and workflow tools over the deterministic core; tools return error dicts, never raise.

Every tool result passes the AI data clearance of plan 199 and leaves an audit record: ``public_catalog.json`` names the column behind each output property.
"""

import contextlib
import functools
import json
import uuid
from pathlib import Path
from typing import Any

import uvicorn
from dibaso_collaboration.contracts import CommentCreateRequest
from dibaso_collaboration.services import add_comment_with_event
from dibaso_common.db import metadata as framework_metadata
from dibaso_common.db.pool import create_pool, load_database_dsn
from dibaso_common.db.rls import rls_connection
from dibaso_common.error_messages import resolve_message
from dibaso_common.errors import AppError, app_error_handler
from dibaso_common.http_security import configure_http_security
from dibaso_common.observability import (
    RequestContextMiddleware,
    configure_logging,
    current_request_id,
    current_trace_id,
    init_tracing,
    log_call,
    metrics_response,
)
from dibaso_common.security.clearance import (
    active_releases,
    clear,
    column_labels,
    record_clearance,
)
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_bool, get_setting
from dibaso_examples.master_data import create_or_merge_contact, force_create_contact, locate
from dibaso_examples.rust_hooks import PlaceAliasResolverPy, get_contact_normalizer
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from dibaso_party.text import canonical_token, cologne_phonetic
from dibaso_workflows import control as workflow_control
from dibaso_workflows.contracts.statuses import TaskStatus
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request as StarletteRequest
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

SERVICE_NAME = "mcp-server"
MCP_TASK_APPROVAL_SETTING = "DIBASO_MCP_ALLOW_TASK_APPROVAL"
_MCP_APPROVER_PRINCIPAL_TYPES = frozenset({"HUMAN"})

mcp = MCPServer("dibaso-mvp")
_transport_security = TransportSecuritySettings(
    allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*"]
    + [h.strip() for h in get_setting("DIBASO_ALLOWED_HOSTS", "").split(",") if h.strip()],
    allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*"],
)
_pool = None
_OUTPUT_SCHEMAS = {
    entry["name"]: entry["output_schema"]
    for entry in json.loads(
        (Path(__file__).parents[2] / "public_catalog.json").read_text(encoding="utf-8")
    )["tools"]
}
_LABELS = column_labels(framework_metadata, example_metadata)


async def _ctx_security(ctx: Context, access_token: str | None) -> SecurityContext:
    request = getattr(ctx.request_context, "request", None) or StarletteRequest(
        {"type": "http", "headers": []}
    )
    authorization = request.headers.get("authorization")
    if access_token and not (authorization or "").lower().startswith("bearer "):
        authorization = f"Bearer {access_token}"
    return await get_security_context(request, authorization=authorization)


def tool(fn):
    """Register ``fn`` as an MCP tool whose result is cleared for the calling client's zone."""

    @functools.wraps(fn)
    async def cleared_call(ctx: Context, *args: Any, **kwargs: Any) -> dict[str, Any]:
        result = await fn(ctx, *args, **kwargs)
        if "error_code" in result:
            return result
        sec = await _ctx_security(ctx, kwargs.get("access_token"))
        client = sec.claims.get("azp")
        local = client and client in get_setting("DIBASO_AI_LOCAL_MCP_CLIENTS", "").split(",")
        zone = "LOCAL" if local else "EXTERNAL"
        mode = get_setting("DIBASO_AI_CLEARANCE_MODE", "observe")
        cleared, columns = clear(
            result,
            _OUTPUT_SCHEMAS[fn.__name__],
            _LABELS,
            zone,
            await active_releases(_pool, sec),
        )
        withheld = sorted(
            c for c, d in columns.items() if d["level"] != "CLEAR" and mode == "enforce"
        )
        await record_clearance(
            _pool,
            sec,
            purpose="mcp_tool",
            name=fn.__name__,
            zone=zone,
            mode=mode,
            client=client,
            columns=columns,
            withheld=withheld,
        )
        return cleared | {"withheld": withheld} if withheld else result

    return mcp.tool()(log_call(fn.__name__)(cleared_call))


def mcp_task_approval_enabled() -> bool:
    return get_bool(MCP_TASK_APPROVAL_SETTING, False)


def _mcp_error(code: str, sec: SecurityContext | None = None, **meta: Any) -> dict[str, Any]:
    return {
        "error_code": code,
        "error": resolve_message(code, sec.locale if sec else "en-US", **meta),
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


def _mcp_error_from(exc: AppError, sec: SecurityContext, **ids: Any) -> dict[str, Any]:
    code = {
        "WF_DEFINITION_NOT_FOUND": "MCP_DEFINITION_NOT_FOUND",
        "WF_RUN_NOT_FOUND": "MCP_RUN_NOT_FOUND",
        "WF_TASK_NOT_FOUND": "MCP_TASK_NOT_FOUND",
    }.get(exc.code, exc.code)
    return _mcp_error(code, sec, **{**dict(exc.meta or {}), **ids})


def _parse_uuid(value: str, field: str, sec: SecurityContext) -> uuid.UUID | dict[str, Any]:
    try:
        return uuid.UUID(str(value))
    except ValueError:
        return _mcp_error("VALIDATION_INVALID_REQUEST", sec, detail=f"{field} must be a UUID")


@tool
async def check_inventory_levels(
    ctx: Context, item_id: str, access_token: str | None = None
) -> dict[str, Any]:
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(
            "SELECT warehouse_id, COALESCE(SUM(quantity), 0) AS qty FROM core.inventory_ledger"
            " WHERE item_id = $1 GROUP BY warehouse_id ORDER BY warehouse_id",
            item_id,
        )
    return {
        "tenant_id": str(sec.tenant_id) if sec.tenant_id else None,
        "item_id": item_id,
        "by_warehouse": [{"warehouse_id": r["warehouse_id"], "qty": str(r["qty"])} for r in rows],
    }


@tool
async def generate_unpaid_invoice_report(
    ctx: Context, access_token: str | None = None
) -> dict[str, Any]:
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(
            "SELECT invoice_id, customer_id, due_date, amount, currency, status"
            " FROM core.unpaid_invoices ORDER BY due_date ASC LIMIT 100"
        )
    return {
        "tenant_id": str(sec.tenant_id) if sec.tenant_id else None,
        "rows": [
            {
                "invoice_id": r["invoice_id"],
                "customer_id": r["customer_id"],
                "due_date": r["due_date"].isoformat(),
                "amount": str(r["amount"]),
                "currency": r["currency"],
                "status": r["status"],
            }
            for r in rows
        ],
    }


@tool
async def customer_search(
    ctx: Context, query: str, access_token: str | None = None
) -> dict[str, Any]:
    """Search contacts by name or city."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    if not query.strip():
        return _mcp_error("MCP_QUERY_EMPTY")
    sec = await _ctx_security(ctx, access_token)
    query_clean = query.strip()
    words = canonical_token(query_clean).split()
    surname = (words or [""])[-1]
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(
            """
            SELECT p.party_id, pe.first_name, pe.last_name, l.city,
                   similarity(pe.surname_norm, $2) AS score
            FROM mdm.party p
            JOIN mdm.person pe USING (tenant_id, party_id)
            LEFT JOIN mdm.party_location pl ON pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id AND pl.valid_to IS NULL
            LEFT JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
            WHERE p.tenant_id = auth.current_tenant_id()
              AND (
                pe.surname_cologne = ANY($1::text[])
                OR pe.surname_dm && daitch_mokotoff($2)
                OR l.city ILIKE '%' || $3 || '%'
              )
            ORDER BY score DESC NULLS LAST
            LIMIT 20
            """,
            [cologne_phonetic(" ".join(words[i:])) for i in range(len(words))],
            surname,
            query_clean,
        )
    return {
        "tenant_id": str(sec.tenant_id) if sec.tenant_id else None,
        "matches": [
            {
                "party_id": str(r["party_id"]),
                "first_name": r["first_name"],
                "last_name": r["last_name"],
                "city": r["city"],
                "score": float(r["score"]) if r["score"] is not None else None,
            }
            for r in rows
        ],
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


@tool
async def customer_preview_create(
    ctx: Context,
    first_name: str,
    last_name: str,
    street_line: str,
    postal_code: str,
    city: str,
    country_code: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Dry-run contact creation to detect duplicates and preview normalisation."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)
    resolver = PlaceAliasResolverPy()
    async with rls_connection(_pool, sec) as conn:
        await resolver.load_from_db(conn)
        norm = get_contact_normalizer().normalize(
            country_code=country_code,
            street_line=street_line,
            postal_code=postal_code,
            city=city,
            first_name=first_name,
            last_name=last_name,
            place_aliases=resolver.to_alias_dict(),
        )
        _, loc = await locate(conn, sec.tenant_id, norm, street_line)
        person = await conn.fetchrow(
            "SELECT party_id FROM mdm.person WHERE tenant_id = $1 AND full_name_key = $2",
            sec.tenant_id,
            norm.full_name_key,
        )
    return {
        "outcome": {
            (True, True): "existing_match",
            (True, False): "duplicate_requires_review",
            (False, True): "existing_address",
            (False, False): "created",
        }[(person is not None, loc is not None)],
        "party_id": str(person["party_id"]) if person else None,
        "normalized_address": {
            "country_code": norm.country_code,
            "postal_code": norm.postal_code,
            "city": norm.city,
            "street_line": norm.street_line,
        },
        "duplicates": [{"party_id": str(person["party_id"])}] if person and not loc else [],
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


@tool
async def customer_commit_create(
    ctx: Context,
    first_name: str,
    last_name: str,
    street_line: str,
    postal_code: str,
    city: str,
    country_code: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Create or merge a customer contact — same logic as the REST/chat paths."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)
    contact = {
        "first_name": first_name,
        "last_name": last_name,
        "street_line": street_line,
        "postal_code": postal_code,
        "city": city,
        "country_code": country_code,
    }
    response_id = None
    async with rls_connection(_pool, sec) as conn:
        result = await create_or_merge_contact(conn, tenant_id=sec.tenant_id, **contact)
        status = {
            "CREATED_NEW_PARTY_NEW_LOCATION": "created",
            "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION": "merged",
            "POSSIBLE_DUPLICATE_REVIEW_REQUIRED": "awaiting_user_confirmation",
            "EXISTING_MATCH_FOUND": "existing_match",
        }.get(result.outcome, result.outcome)
        if status == "awaiting_user_confirmation":
            response_id = str(uuid.uuid4())
            await conn.execute(
                "INSERT INTO workflow.hitl_request"
                " (tenant_id, response_id, status, payload, request_id, trace_id)"
                " VALUES ($1, $2, 'PENDING', $3::jsonb, $4, $5)",
                sec.tenant_id,
                response_id,
                json.dumps(
                    {
                        "kind": "master_data_contact_review",
                        **contact,
                        "existing_party_id": result.existing_party_id,
                    }
                ),
                current_request_id(),
                current_trace_id(),
            )
    return {
        "status": status,
        "party_id": result.party_id,
        "response_id": response_id,
        "message": result.message,
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


@tool
async def customer_resolve_duplicate(
    ctx: Context,
    response_id: str,
    decision: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Resolve a pending HITL duplicate review (create_new_at_new_location | cancel)."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    hitl_status = {"create_new_at_new_location": "APPROVED", "cancel": "REJECTED"}.get(decision)
    if hitl_status is None:
        return _mcp_error("MCP_INVALID_DECISION", decision=decision)
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)
    rid = _parse_uuid(response_id, "response_id", sec)
    if isinstance(rid, dict):
        return rid
    async with rls_connection(_pool, sec) as conn:
        row = await conn.fetchrow(
            "UPDATE workflow.hitl_request SET status = $3"
            " WHERE tenant_id = $1 AND response_id = $2 AND status = 'PENDING' RETURNING payload",
            sec.tenant_id,
            rid,
            hitl_status,
        )
        if row is None:
            known = await conn.fetchval(
                "SELECT 1 FROM workflow.hitl_request WHERE tenant_id = $1 AND response_id = $2",
                sec.tenant_id,
                rid,
            )
            code = "MCP_HITL_ALREADY_RESOLVED" if known else "MCP_HITL_NOT_FOUND"
            return _mcp_error(code, sec, response_id=response_id)
        if decision == "cancel":
            return {
                "status": "cancelled",
                "party_id": None,
                "message": "Contact creation cancelled.",
                "request_id": current_request_id(),
                "trace_id": current_trace_id(),
            }
        payload = json.loads(row["payload"])
        result = await force_create_contact(
            conn,
            tenant_id=sec.tenant_id,
            first_name=payload["first_name"],
            last_name=payload["last_name"],
            street_line=payload["street_line"],
            postal_code=payload["postal_code"],
            city=payload["city"],
            country_code=payload["country_code"],
        )
    return {
        "status": "created",
        "party_id": result.party_id,
        "message": result.message,
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


@tool
async def start_workflow(
    ctx: Context,
    slug: str,
    input_json: dict | None = None,
    trigger_kind: str = "API",
    primary_resource_urn: str | None = None,
    idempotency_key: str | None = None,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Start a run of the latest enabled workflow definition for a slug."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    try:
        started, thread_id = await workflow_control.start_run(
            _pool,
            sec,
            slug=slug,
            input_json=input_json,
            trigger_kind=trigger_kind,
            idempotency_key=idempotency_key,
            primary_resource_urn=primary_resource_urn,
        )
    except AppError as exc:
        return _mcp_error_from(exc, sec, slug=slug)
    return {
        "run_id": str(started.run_id),
        "slug": started.slug,
        "version": started.version,
        "status": started.status,
        "reused": started.reused,
        "collab_thread_id": str(thread_id) if thread_id else None,
    }


@tool
async def get_workflow_status(
    ctx: Context,
    run_id: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Get the status of a workflow run including tasks and recent events."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    rid = _parse_uuid(run_id, "run_id", sec)
    if isinstance(rid, dict):
        return rid
    async with rls_connection(_pool, sec) as conn:
        run = await conn.fetchrow(
            "SELECT run_id, slug, version, status, started_at, ended_at, trigger_kind, collab_thread_id, run_revision FROM workflow.biz_workflow_run WHERE run_id = $1",
            rid,
        )
        if not run:
            return _mcp_error("MCP_RUN_NOT_FOUND", sec, run_id=run_id)
        tasks = await conn.fetch(
            "SELECT task_id, node_key, status, actor_kind, attempt, started_at, ended_at FROM workflow.biz_task_instance WHERE run_id = $1 ORDER BY created_at",
            rid,
        )
        events = await conn.fetch(
            "SELECT event_type, from_status, to_status, actor, created_at FROM workflow.biz_run_event WHERE run_id = $1 ORDER BY created_at DESC LIMIT 20",
            rid,
        )
    return {
        "run": dict(run),
        "tasks": [dict(t) for t in tasks],
        "recent_events": [dict(e) for e in events],
    }


@tool
async def list_pending_approvals(
    ctx: Context,
    access_token: str | None = None,
) -> dict[str, Any]:
    """List workflow tasks waiting for approval.

    Always available (read-only), even when approving over MCP is disabled.
    ``approval_via_mcp_enabled`` tells the client whether ``approve_task``
    will work or whether a human must approve in the UI / REST API.
    """
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(
            "SELECT ti.task_id, ti.run_id, ti.node_key, ti.assignee_ref, wr.slug, wr.version FROM workflow.biz_task_instance ti JOIN workflow.biz_workflow_run wr ON wr.run_id = ti.run_id WHERE ti.status = $1 ORDER BY ti.created_at LIMIT 50",
            TaskStatus.WAITING_APPROVAL.value,
        )
    return {
        "pending_approvals": [dict(r) for r in rows],
        "approval_via_mcp_enabled": mcp_task_approval_enabled(),
    }


@tool
async def approve_task(
    ctx: Context,
    task_id: str,
    reason: str | None = None,
    evidence_ref: str | None = None,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Approve a workflow task that is waiting for approval.

    DISABLED BY DEFAULT. Returns MCP_TASK_APPROVAL_DISABLED unless the server
    sets DIBASO_MCP_ALLOW_TASK_APPROVAL=1. Rationale and the decision record:
    docs/architecture/mcp_task_approval_gate.md.
    """
    if not mcp_task_approval_enabled():
        return _mcp_error("MCP_TASK_APPROVAL_DISABLED")
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    if str(sec.principal_type).upper() not in _MCP_APPROVER_PRINCIPAL_TYPES:
        return _mcp_error(
            "MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN",
            sec,
            principal_type=sec.principal_type,
        )
    tid = _parse_uuid(task_id, "task_id", sec)
    if isinstance(tid, dict):
        return tid
    try:
        return await workflow_control.approve_task(
            _pool,
            sec,
            tid,
            reason=reason,
            evidence_ref=evidence_ref,
            channel="mcp",
        )
    except AppError as exc:
        return _mcp_error_from(exc, sec, task_id=task_id)


@tool
async def rewind_run(
    ctx: Context,
    run_id: str,
    from_node_key: str,
    mode: str = "reset_downstream",
    reason: str | None = None,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Rewind a workflow run so it resumes from a specific node."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    rid = _parse_uuid(run_id, "run_id", sec)
    if isinstance(rid, dict):
        return rid
    try:
        return await workflow_control.rewind_run(
            _pool,
            sec,
            rid,
            from_node_key=from_node_key,
            mode=mode,
            reason=reason,
        )
    except AppError as exc:
        return _mcp_error_from(exc, sec, run_id=run_id)


@tool
async def add_workflow_comment(
    ctx: Context,
    run_id: str,
    body_markdown: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Add a comment to a workflow run's collaboration thread."""
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    rid = _parse_uuid(run_id, "run_id", sec)
    if isinstance(rid, dict):
        return rid
    async with rls_connection(_pool, sec) as conn:
        thread_id = await conn.fetchval(
            "SELECT collab_thread_id FROM workflow.biz_workflow_run WHERE run_id = $1", rid
        )
    if not thread_id:
        return _mcp_error("MCP_RUN_NO_THREAD", sec, run_id=run_id)
    try:
        comment = await add_comment_with_event(
            _pool, sec, CommentCreateRequest(thread_id=thread_id, body_markdown=body_markdown)
        )
    except AppError as exc:
        return _mcp_error_from(exc, sec, run_id=run_id)
    return {"comment_id": str(comment.comment_id), "thread_id": str(thread_id)}


@log_call("health")
async def health(_: StarletteRequest) -> JSONResponse:
    return JSONResponse({"status": "ok", "service": SERVICE_NAME})


@log_call("metrics")
async def metrics(_: StarletteRequest):
    return metrics_response()


@contextlib.asynccontextmanager
@log_call("lifespan")
async def lifespan(_: Starlette):
    global _pool
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)
    _pool = await create_pool(load_database_dsn(), min_size=1, max_size=10)
    async with mcp.session_manager.run():
        yield
    await _pool.close()
    _pool = None


asgi_app = Starlette(
    routes=[
        Route("/health", health),
        Route("/metrics", metrics),
        Mount(
            "/",
            mcp.streamable_http_app(
                json_response=True, stateless_http=True, transport_security=_transport_security
            ),
        ),
    ],
    middleware=[Middleware(RequestContextMiddleware, service_name=SERVICE_NAME)],
    lifespan=lifespan,
    exception_handlers={AppError: app_error_handler},
)
configure_http_security(asgi_app)


def main() -> None:
    uvicorn.run(
        asgi_app,
        host="0.0.0.0",
        port=8030,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
