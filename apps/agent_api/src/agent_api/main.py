"""agent_api composition root: AI demo, extension preview and master-data chat routes plus the inventory/invoice chat MVP."""

import asyncio
from contextlib import asynccontextmanager
from typing import Any

from dibaso_ai_runtime.errors import AI_ERRORS, AIRuntimeError
from dibaso_common.db.pool import create_pool, load_database_dsn
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError, app_error_handler, register_exception_handlers
from dibaso_common.http_security import configure_http_security
from dibaso_common.observability import (
    RequestContextMiddleware,
    configure_logging,
    init_tracing,
    log_call,
    metrics_response,
    start_named_span,
)
from dibaso_common.responses import DEFAULT_JSON_RESPONSE_CLASS
from dibaso_common.runtime.free_threading import explain_threading_mode
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.service_availability import ServiceDescriptor, ServiceRegistry
from dibaso_common.settings import get_setting
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_examples.extension_previews import router as extension_previews_router
from dibaso_examples.master_data_chat import router as master_data_chat_router
from dibaso_examples.master_data_chat import set_pool as set_master_data_chat_pool
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

from agent_api.ai_runtime_demo import router as ai_runtime_demo_router

SERVICE_NAME = "agent-api"

_pool = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str
    evidence: list[dict[str, Any]]


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)

    global _pool
    _pool = await create_pool(load_database_dsn(), min_size=1, max_size=10)
    set_master_data_chat_pool(_pool)

    ec_config = EnterpriseCoreConfig.from_env()
    ec_client = EnterpriseCoreClient(ec_config)
    ServiceRegistry.instance().register(
        ServiceDescriptor(
            service_id="enterprise_core",
            health_url=f"{ec_config.base_url}/health",
            capabilities_url=f"{ec_config.base_url}/v1/capabilities",
        ),
        enabled=ec_config.enabled,
    )

    try:
        yield
    finally:
        await ec_client.close()
        await _pool.close()


app = FastAPI(
    default_response_class=DEFAULT_JSON_RESPONSE_CLASS, title="dibaso Agent API", lifespan=lifespan
)
register_exception_handlers(app)


async def _ai_runtime_error_handler(request: Request, exc: AIRuntimeError) -> JSONResponse:
    response = await app_error_handler(request, AppError(exc.code))
    response.status_code = AI_ERRORS[exc.code][1]
    return response


app.add_exception_handler(AIRuntimeError, _ai_runtime_error_handler)
app.add_middleware(RequestContextMiddleware, service_name=SERVICE_NAME)
configure_http_security(app)
app.include_router(master_data_chat_router)
app.include_router(extension_previews_router)
app.include_router(ai_runtime_demo_router)


@app.get("/health")
@log_call("health")
async def health() -> dict:
    return {"status": "ok", "service": SERVICE_NAME, "threading": explain_threading_mode()}


@app.get("/metrics")
@log_call("metrics")
async def metrics():
    return metrics_response()


async def _tool_inventory(ctx: SecurityContext, item_id: str) -> dict:
    with start_named_span(
        "tool.check_inventory_levels", attributes={"dibaso.tool": "check_inventory_levels"}
    ):
        async with rls_connection(_pool, ctx) as conn:
            rows = await conn.fetch(
                """
                SELECT warehouse_id, COALESCE(SUM(quantity), 0) AS qty
                FROM core.inventory_ledger
                WHERE item_id = $1
                GROUP BY warehouse_id
                ORDER BY warehouse_id;
                """,
                item_id,
            )
    return {
        "tool": "check_inventory_levels",
        "item_id": item_id,
        "by_warehouse": [{"warehouse_id": r["warehouse_id"], "qty": str(r["qty"])} for r in rows],
    }


async def _tool_unpaid(ctx: SecurityContext) -> dict:
    with start_named_span(
        "tool.generate_unpaid_invoice_report",
        attributes={"dibaso.tool": "generate_unpaid_invoice_report"},
    ):
        async with rls_connection(_pool, ctx) as conn:
            rows = await conn.fetch(
                """
                SELECT invoice_id, customer_id, due_date, amount, currency, status
                FROM core.unpaid_invoices
                ORDER BY due_date ASC
                LIMIT 20;
                """
            )
    return {
        "tool": "generate_unpaid_invoice_report",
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


@app.post("/v1/chat")
@log_call("chat")
async def chat(body: dict, ctx: SecurityContext = Depends(get_security_context)) -> dict:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    try:
        msg = ChatRequest.model_validate(body).message.strip()
    except ValidationError as e:
        raise AppError("VALIDATION_INVALID_REQUEST", meta={"detail": str(e)}) from e

    msg_l = msg.lower()
    wants_inventory = "inventory" in msg_l or "stock" in msg_l
    wants_unpaid = "unpaid" in msg_l or "overdue" in msg_l
    if not (wants_inventory or wants_unpaid):
        return ChatResponse(
            message=(
                "I can help with inventory or unpaid invoices in this MVP. "
                "Try: 'inventory for ITEM-0001' or 'show unpaid invoices'."
            ),
            evidence=[],
        ).model_dump()
    item_id = next(
        (t.upper() for t in msg.replace(",", " ").split() if t.upper().startswith("ITEM-")),
        "ITEM-0001",
    )

    async with asyncio.TaskGroup() as tg:
        inv_task = tg.create_task(_tool_inventory(ctx, item_id)) if wants_inventory else None
        unpaid_task = tg.create_task(_tool_unpaid(ctx)) if wants_unpaid else None

    evidence: list[dict[str, Any]] = []
    lines: list[str] = []
    if inv_task:
        inventory = inv_task.result()
        evidence.append(inventory)
        lines.append(f"Inventory for {item_id}:")
        lines += [f"- {row['warehouse_id']}: {row['qty']}" for row in inventory["by_warehouse"]]
    if unpaid_task:
        unpaid = unpaid_task.result()
        evidence.append(unpaid)
        lines.append(f"Unpaid invoices (showing {len(unpaid['rows'])}):")
        lines.append(f"- Overdue: {sum(r['status'] == 'OVERDUE' for r in unpaid['rows'])}")

    return ChatResponse(message="\n".join(lines), evidence=evidence).model_dump()


def main() -> None:
    import uvicorn

    uvicorn.run(
        "agent_api.main:app",
        host="0.0.0.0",
        port=8020,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
