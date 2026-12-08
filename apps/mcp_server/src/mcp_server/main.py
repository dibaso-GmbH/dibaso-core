from __future__ import annotations

import contextlib
import json
import uuid
from typing import Any

import uvicorn
from dibaso_common.db.pool import create_pool, load_database_dsn
from dibaso_common.db.rls import rls_connection
from dibaso_common.error_messages import resolve_message
from dibaso_common.errors import AppError, app_error_handler
from dibaso_common.observability import (
    RequestContextMiddleware,
    configure_logging,
    current_request_id,
    current_trace_id,
    init_tracing,
    log_call,
    metrics_response,
)
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.service_availability import ServiceDescriptor, ServiceRegistry
from dibaso_common.settings import get_bool, get_setting
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_examples.master_data import create_or_merge_contact, force_create_contact
from dibaso_examples.rust_hooks import _canonical_token, _cologne_phonetic
from dibaso_workflows import control as workflow_control
from dibaso_workflows.contracts.statuses import TaskStatus
from mcp.server.fastmcp import Context, FastMCP
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request as StarletteRequest
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

SERVICE_NAME = "mcp-server"

mcp = FastMCP("dibaso-mvp", stateless_http=True, json_response=True)
_pool = None
_ec_client: EnterpriseCoreClient | None = None


def _try_extract_bearer_from_ctx(ctx: Context) -> str | None:
    req_ctx = getattr(ctx, "request_context", None)
    if req_ctx is None:
        return None
    meta = getattr(req_ctx, "meta", None)
    if isinstance(meta, dict):
        headers = meta.get("headers")
        if isinstance(headers, dict):
            auth = headers.get("authorization") or headers.get("Authorization")
            if isinstance(auth, str):
                return auth
    headers = getattr(req_ctx, "headers", None)
    if isinstance(headers, dict):
        auth = headers.get("authorization") or headers.get("Authorization")
        if isinstance(auth, str):
            return auth
    return None


async def _ctx_security(ctx: Context, access_token: str | None) -> SecurityContext:
    auth = _try_extract_bearer_from_ctx(ctx)
    if auth and auth.lower().startswith("bearer "):
        request = StarletteRequest({"type": "http", "headers": []})
        return await get_security_context(request, authorization=auth)
    if access_token:
        request = StarletteRequest({"type": "http", "headers": []})
        return await get_security_context(request, authorization=f"Bearer {access_token}")
    request = StarletteRequest({"type": "http", "headers": []})
    return await get_security_context(request, authorization=None)  # type: ignore[arg-type]


# ── MCP result helpers ───────────────────────────────────────────────────────
# MCP tools return ``{'error_code', 'error'}`` dicts instead of raising
# (docs/development/error-handling-rules.md §4). Guarded by
# apps/mcp_server/tests/test_mcp_workflow_tools.py.

# Operator opt-in for the ``approve_task`` tool. OFF by default (fail closed).
# Decision record: docs/architecture/mcp_task_approval_gate.md
MCP_TASK_APPROVAL_SETTING = "DIBASO_MCP_ALLOW_TASK_APPROVAL"

# Principal types allowed to approve over MCP (allow-list: fail closed for
# AGENT, VENDOR, CUSTOMER and any future type).
_MCP_APPROVER_PRINCIPAL_TYPES = frozenset({"HUMAN"})

# Shared control-plane errors are re-coded into the pre-existing MCP_* tool
# result vocabulary; everything else passes through unchanged.
_WF_TO_MCP_ERROR = {
    "WF_DEFINITION_NOT_FOUND": "MCP_DEFINITION_NOT_FOUND",
    "WF_RUN_NOT_FOUND": "MCP_RUN_NOT_FOUND",
    "WF_TASK_NOT_FOUND": "MCP_TASK_NOT_FOUND",
}


def mcp_task_approval_enabled() -> bool:
    """True only when an operator explicitly opted in. Read per call so a
    config change (or a test) takes effect without a restart."""
    return get_bool(MCP_TASK_APPROVAL_SETTING, False)


def _mcp_error(code: str, sec: SecurityContext | None = None, **meta: Any) -> dict[str, Any]:
    locale = getattr(sec, "locale", None) or "en-US"
    return {
        "error_code": code,
        "error": resolve_message(code, locale, **meta),
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


def _mcp_error_from(exc: AppError, sec: SecurityContext | None, **ids: Any) -> dict[str, Any]:
    code = _WF_TO_MCP_ERROR.get(exc.code, exc.code)
    return _mcp_error(code, sec, **{**dict(exc.meta or {}), **ids})


def _parse_uuid(value: str, field: str, sec: SecurityContext | None) -> uuid.UUID | dict[str, Any]:
    try:
        return uuid.UUID(str(value))
    except ValueError, TypeError, AttributeError:
        return _mcp_error("VALIDATION_INVALID_REQUEST", sec, detail=f"{field} must be a UUID")


@mcp.tool()
@log_call("check_inventory_levels")
async def check_inventory_levels(
    ctx: Context, item_id: str, access_token: str | None = None
) -> dict[str, Any]:
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    # catalog: core.inventory_ledger/check_levels
    sql = """
    SELECT warehouse_id, COALESCE(SUM(quantity), 0) AS qty
    FROM core.inventory_ledger
    WHERE item_id = $1
    GROUP BY warehouse_id
    ORDER BY warehouse_id;
    """
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(sql, item_id)
    return {
        "tenant_id": str(sec.tenant_id) if sec.tenant_id else None,
        "item_id": item_id,
        "by_warehouse": [{"warehouse_id": r["warehouse_id"], "qty": str(r["qty"])} for r in rows],
    }


@mcp.tool()
@log_call("generate_unpaid_invoice_report")
async def generate_unpaid_invoice_report(
    ctx: Context, access_token: str | None = None
) -> dict[str, Any]:
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    # catalog: core.unpaid_invoices/list_unpaid
    sql = """
    SELECT invoice_id, customer_id, due_date, amount, currency, status
    FROM core.unpaid_invoices
    ORDER BY due_date ASC
    LIMIT 100;
    """
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(sql)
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


# ── Customer master-data stewardship tools ──────────────────────────────────


def _extract_query_surname(query: str) -> str:
    """Extract the likely surname from a free-text search query.

    Heuristic: the last whitespace-separated token is the surname.
    If the query is a single token, use it as the surname.
    """
    tokens = _canonical_token(query).split()
    return tokens[-1] if tokens else ""


@mcp.tool()
@log_call("customer_search")
async def customer_search(
    ctx: Context, query: str, access_token: str | None = None
) -> dict[str, Any]:
    """Search contacts by name or city."""
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    if not query.strip():
        return _mcp_error("MCP_QUERY_EMPTY")
    sec = await _ctx_security(ctx, access_token)

    query_clean = query.strip()
    query_surname = _extract_query_surname(query_clean)
    query_cologne = _cologne_phonetic(query_surname) if query_surname else ""

    # Two-phase search:
    # Phase 1 — Phonetic block: surname_cologne match OR surname_dm overlap
    # Phase 2 — Trigram ranking on surname_norm
    # Fallback: city ILIKE for city-based searches
    # catalog: mdm.person/search_phonetic
    sql = """
    SELECT p.party_id, pe.first_name, pe.last_name, l.city,
           similarity(pe.surname_norm, $2) AS score
    FROM mdm.party p
    JOIN mdm.person pe USING (tenant_id, party_id)
    LEFT JOIN mdm.party_location pl ON pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id AND pl.valid_to IS NULL
    LEFT JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
    WHERE p.tenant_id = auth.current_tenant_id()
      AND (
        pe.surname_cologne = $1
        OR pe.surname_dm && daitch_mokotoff($2)
        OR l.city ILIKE '%' || $3 || '%'
      )
    ORDER BY score DESC NULLS LAST
    LIMIT 20;
    """
    async with rls_connection(_pool, sec) as conn:
        rows = await conn.fetch(sql, query_cologne, query_surname, query_clean)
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


@mcp.tool()
@log_call("customer_preview_create")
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
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)
    from dibaso_examples.rust_hooks import PlaceAliasResolverPy, get_contact_normalizer

    resolver = PlaceAliasResolverPy()
    async with rls_connection(_pool, sec) as conn:
        await resolver.load_from_db(conn)
    place_aliases = resolver.to_alias_dict()
    norm = get_contact_normalizer().normalize(
        country_code=country_code,
        street_line=street_line,
        postal_code=postal_code,
        city=city,
        first_name=first_name,
        last_name=last_name,
        place_aliases=place_aliases,
    )
    normalized = {
        "country_code": norm.country_code,
        "postal_code": norm.postal_code,
        "city": norm.city,
        "street_line": norm.street_line,
    }
    async with rls_connection(_pool, sec) as conn:
        # catalog: mdm.location/lookup_by_hash
        loc = await conn.fetchrow(
            "SELECT location_id FROM mdm.location WHERE tenant_id = $1 AND address_hash = $2",
            sec.tenant_id,
            norm.address_hash,
        )
        # catalog: mdm.person/lookup_by_name_key
        person = await conn.fetchrow(
            "SELECT party_id FROM mdm.person WHERE tenant_id = $1 AND full_name_key = $2",
            sec.tenant_id,
            norm.full_name_key,
        )
    if person and loc:
        outcome = "existing_match"
    elif person and not loc:
        outcome = "duplicate_requires_review"
    elif loc:
        outcome = "created"
    else:
        outcome = "created"
    return {
        "outcome": outcome,
        "party_id": str(person["party_id"]) if person else None,
        "normalized_address": normalized,
        "duplicates": [{"party_id": str(person["party_id"])}] if person and not loc else [],
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


@mcp.tool()
@log_call("customer_commit_create")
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
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)

    async with rls_connection(_pool, sec) as conn:
        result = await create_or_merge_contact(
            conn,
            tenant_id=sec.tenant_id,
            first_name=first_name,
            last_name=last_name,
            street_line=street_line,
            postal_code=postal_code,
            city=city,
            country_code=country_code,
        )

    status_map = {
        "CREATED_NEW_PARTY_NEW_LOCATION": "created",
        "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION": "merged",
        "POSSIBLE_DUPLICATE_REVIEW_REQUIRED": "awaiting_user_confirmation",
        "EXISTING_MATCH_FOUND": "existing_match",
    }
    status = status_map.get(result.outcome, result.outcome)

    response_id = None
    if status == "awaiting_user_confirmation":
        response_id = str(uuid.uuid4())
        async with rls_connection(_pool, sec) as conn:
            # WRITE — not catalog-managed
            await conn.execute(
                """
                INSERT INTO workflow.hitl_request
                    (tenant_id, response_id, status, payload, request_id, trace_id)
                VALUES
                    ($1, $2, 'PENDING', $3::jsonb, $4, $5)
                """,
                sec.tenant_id,
                response_id,
                json.dumps(
                    {
                        "kind": "master_data_contact_review",
                        "first_name": first_name,
                        "last_name": last_name,
                        "street_line": street_line,
                        "postal_code": postal_code,
                        "city": city,
                        "country_code": country_code,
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


@mcp.tool()
@log_call("customer_resolve_duplicate")
async def customer_resolve_duplicate(
    ctx: Context,
    response_id: str,
    decision: str,
    access_token: str | None = None,
) -> dict[str, Any]:
    """Resolve a pending HITL duplicate review (create_new_at_new_location | cancel)."""
    global _pool
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    if decision not in ("create_new_at_new_location", "cancel"):
        return _mcp_error("MCP_INVALID_DECISION", decision=decision)
    sec = await _ctx_security(ctx, access_token)
    if sec.tenant_id is None:
        return _mcp_error("MCP_MISSING_TENANT", sec)

    async with rls_connection(_pool, sec) as conn:
        # catalog: workflow.hitl_request/lookup_by_response_id
        row = await conn.fetchrow(
            "SELECT payload, status FROM workflow.hitl_request WHERE tenant_id = $1 AND response_id = $2",
            sec.tenant_id,
            response_id,
        )
        if not row:
            return _mcp_error("MCP_HITL_NOT_FOUND", sec, response_id=response_id)
        if row["status"] != "PENDING":
            return _mcp_error("MCP_HITL_ALREADY_RESOLVED", sec, response_id=response_id)

        if decision == "cancel":
            # WRITE — not catalog-managed
            await conn.execute(
                "UPDATE workflow.hitl_request SET status = 'REJECTED' WHERE tenant_id = $1 AND response_id = $2",
                sec.tenant_id,
                response_id,
            )
            return {
                "status": "cancelled",
                "party_id": None,
                "message": "Contact creation cancelled.",
                "request_id": current_request_id(),
                "trace_id": current_trace_id(),
            }

        payload = json.loads(row["payload"]) if isinstance(row["payload"], str) else row["payload"]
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
        # WRITE — not catalog-managed
        await conn.execute(
            "UPDATE workflow.hitl_request SET status = 'APPROVED' WHERE tenant_id = $1 AND response_id = $2",
            sec.tenant_id,
            response_id,
        )
    return {
        "status": "created",
        "party_id": result.party_id,
        "message": result.message,
        "request_id": current_request_id(),
        "trace_id": current_trace_id(),
    }


# ── Workflow orchestration tools ─────────────────────────────────────────────
#
# These tools are thin adapters over ``dibaso_workflows.control`` / the run
# launcher — the SAME functions the core_api HTTP routes call — so MCP and REST
# enforce identical invariants (segregation of duties, decision recording,
# run resume, idempotency, RUN_STARTED events, collab threads).
#
# ``approve_task`` is additionally gated by DIBASO_MCP_ALLOW_TASK_APPROVAL
# (OFF by default). Read docs/architecture/mcp_task_approval_gate.md before
# changing that gate.


@mcp.tool()
@log_call("start_workflow")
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


@mcp.tool()
@log_call("get_workflow_status")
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


@mcp.tool()
@log_call("list_pending_approvals")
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


@mcp.tool()
@log_call("approve_task")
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
    # Gate 1 — operator opt-in. Checked FIRST, before auth or DB access, so a
    # default install cannot be coaxed into approving anything over MCP.
    if not mcp_task_approval_enabled():
        return _mcp_error("MCP_TASK_APPROVAL_DISABLED")
    if _pool is None:
        return _mcp_error("DB_NOT_READY")
    sec = await _ctx_security(ctx, access_token)

    # Gate 2 — only human principals (blocks agent service accounts).
    if str(sec.principal_type).upper() not in _MCP_APPROVER_PRINCIPAL_TYPES:
        return _mcp_error(
            "MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN",
            sec,
            principal_type=sec.principal_type,
        )

    tid = _parse_uuid(task_id, "task_id", sec)
    if isinstance(tid, dict):
        return tid

    # Gate 3+ — the shared control plane: segregation of duties, decision
    # recorded in output_json, TASK_APPROVED event, run resume. channel='mcp'
    # marks the approval's origin in the audit trail.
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


@mcp.tool()
@log_call("rewind_run")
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


@mcp.tool()
@log_call("add_workflow_comment")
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
        row = await conn.fetchrow(
            "SELECT collab_thread_id FROM workflow.biz_workflow_run WHERE run_id = $1",
            rid,
        )
    if not row or not row["collab_thread_id"]:
        return _mcp_error("MCP_RUN_NO_THREAD", sec, run_id=run_id)

    from dibaso_collaboration.contracts import CommentCreateRequest
    from dibaso_collaboration.services import add_comment_with_event

    try:
        comment = await add_comment_with_event(
            _pool,
            sec,
            CommentCreateRequest(thread_id=row["collab_thread_id"], body_markdown=body_markdown),
        )
    except AppError as exc:
        return _mcp_error_from(exc, sec, run_id=run_id)
    return {"comment_id": str(comment.comment_id), "thread_id": str(row["collab_thread_id"])}


@log_call("health")
async def health(_: StarletteRequest) -> JSONResponse:
    return JSONResponse({"status": "ok", "service": SERVICE_NAME})


@log_call("metrics")
async def metrics(_: StarletteRequest):
    return metrics_response()


@contextlib.asynccontextmanager
@log_call("lifespan")
async def lifespan(app: Starlette):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)
    global _pool, _ec_client
    dsn = load_database_dsn()
    _pool = await create_pool(dsn, min_size=1, max_size=10)

    # Wire Enterprise Core client + service registry
    ec_config = EnterpriseCoreConfig.from_env()
    _ec_client = EnterpriseCoreClient(ec_config)
    registry = ServiceRegistry.instance()
    registry.register(
        ServiceDescriptor(
            service_id="enterprise_core",
            health_url=f"{ec_config.base_url}/health",
            capabilities_url=f"{ec_config.base_url}/v1/capabilities",
        ),
        enabled=ec_config.enabled,
    )

    async with mcp.session_manager.run():
        yield
    if _ec_client is not None:
        await _ec_client.close()
        _ec_client = None
    if _pool is not None:
        await _pool.close()
        _pool = None


asgi_app = Starlette(
    routes=[
        Route("/health", health),
        Route("/metrics", metrics),
        Mount("/", mcp.streamable_http_app()),
    ],
    middleware=[Middleware(RequestContextMiddleware, service_name=SERVICE_NAME)],
    lifespan=lifespan,
    exception_handlers={AppError: app_error_handler},
)

# Apply shared HTTP security (HTTPS redirect, trusted hosts, HSTS)
# mcp_server uses Starlette directly — wrap via a temporary FastAPI-compatible shim

if get_setting("DIBASO_ENFORCE_HTTPS_REDIRECT", "false").lower() == "true":
    asgi_app.add_middleware(HTTPSRedirectMiddleware)
_allowed = [h.strip() for h in get_setting("DIBASO_ALLOWED_HOSTS", "").split(",") if h.strip()]
if _allowed:
    asgi_app.add_middleware(TrustedHostMiddleware, allowed_hosts=_allowed)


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
