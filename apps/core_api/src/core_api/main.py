from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from dibaso_common.db.pool import create_pool, load_database_dsn
from dibaso_common.db.rls import rls_connection
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_common.errors import AppError, register_exception_handlers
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
from dibaso_common.runtime.executors import cpu_executor
from dibaso_common.runtime.free_threading import explain_threading_mode
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.service_availability import ServiceDescriptor, ServiceRegistry
from dibaso_common.settings import get_setting
from dibaso_composition import ExtensionI18nRuntime, ExtensionUiRuntime
from dibaso_composition.api import router as composition_router
from dibaso_composition.api import set_pool as set_composition_pool
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_examples import register_ui_entities
from dibaso_examples.customer_extension_bundle import router as customer_extension_bundle_router
from dibaso_examples.customer_linkedin_extension import router as customer_linkedin_extension_router
from dibaso_examples.customer_notes_extension import router as customer_notes_extension_router
from dibaso_examples.customer_vendor_bank_accounts_extension import (
    router as customer_vendor_bank_accounts_extension_router,
)
from dibaso_examples.master_data import router as master_data_router
from dibaso_examples.master_data import set_pool as set_master_data_pool
from dibaso_examples.session_api import router as session_api_router
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from dibaso_examples.ui_action_flows import (
    router as ui_action_flows_router,
)
from dibaso_examples.ui_action_flows import (
    set_pool as set_ui_action_flows_pool,
)
from dibaso_ui_runtime import (
    OmnibarService,
    UiDiffOverlay,
    assert_no_route_collisions,
    bootstrap_ui_runtime,
    build_omnibar_router,
)
from fastapi import Depends, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from core_api.collaboration_api import router as collaboration_router
from core_api.collaboration_api import set_pool as set_collaboration_pool
from core_api.push_api import router as push_router
from core_api.push_api import set_pool as set_push_pool
from core_api.settings_api import router as settings_router
from core_api.settings_api import set_pool as set_settings_pool
from core_api.workflow_api import router as workflow_router
from core_api.workflow_api import set_pool as set_workflow_pool

SERVICE_NAME = "core-api"
SCHEMA_METADATA = [framework_metadata, example_metadata]

_pool = None
_ec_client: EnterpriseCoreClient | None = None
_ext_i18n_runtime: ExtensionI18nRuntime | None = None
_ext_ui_runtime: ExtensionUiRuntime | None = None

# Active extension set for this deployment (plan 160 E6). Their UI labels and
# AppError messages are materialised at runtime from the package manifests via
# the lifecycle-isolating ExtensionI18nRuntime — never a static text import.
_EXAMPLES_ROOT = Path(__file__).resolve().parents[4] / "examples"
_ACTIVE_EXTENSION_MANIFESTS = [
    # customer-core MUST activate first: the field extensions depend on it.
    _EXAMPLES_ROOT / "customer_master_data_pack" / "customer_core" / "extension.manifest.json",
    _EXAMPLES_ROOT / "customer_notes_extension" / "extension.manifest.json",
    _EXAMPLES_ROOT / "customer_linkedin_extension" / "extension.manifest.json",
    _EXAMPLES_ROOT / "customer_vendor_bank_accounts_extension" / "extension.manifest.json",
]


def mount_ui_runtime(app: FastAPI, pool) -> UiDiffOverlay:
    router, registry, overlay = bootstrap_ui_runtime(pool=pool)
    omnibar = OmnibarService(pool)
    register_ui_entities(registry, pool=pool, omnibar=omnibar)
    app.include_router(router)
    app.include_router(build_omnibar_router(omnibar))
    assert_no_route_collisions(app)
    return overlay


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)

    global _pool, _ec_client, _ext_i18n_runtime, _ext_ui_runtime
    dsn = load_database_dsn()
    _pool = await create_pool(dsn, min_size=1, max_size=10)
    set_master_data_pool(_pool)
    set_ui_action_flows_pool(_pool)
    set_composition_pool(_pool)
    set_push_pool(_pool)
    set_collaboration_pool(_pool)
    set_settings_pool(_pool)
    set_workflow_pool(_pool)

    _ui_overlay = mount_ui_runtime(app, _pool)

    # Materialise the active extension set's UI labels + AppError messages
    # from their package manifests (plan 160 E6). Lifecycle isolation: these
    # are loaded from disk capsules, not static text imports, so an inactive
    # extension leaks no translations into active resolution.
    _ext_i18n_runtime = ExtensionI18nRuntime()
    _ext_i18n_runtime.activate_manifests(list(_ACTIVE_EXTENSION_MANIFESTS))

    # Apply the active extension set's UI diffs (add_tab/add_section/add_field)
    # to the views the generic UI runtime serves (plan 162 R2). Same lifecycle
    # isolation as i18n: deactivating an extension removes its tabs cleanly.
    _ext_ui_runtime = ExtensionUiRuntime(_ui_overlay)
    _ext_ui_runtime.activate_manifests(list(_ACTIVE_EXTENSION_MANIFESTS))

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

    try:
        yield
    finally:
        if _ext_ui_runtime is not None:
            _ext_ui_runtime.deactivate_all()
            _ext_ui_runtime = None
        if _ext_i18n_runtime is not None:
            _ext_i18n_runtime.deactivate_all()
            _ext_i18n_runtime = None
        if _ec_client is not None:
            await _ec_client.close()
            _ec_client = None
        if _pool is not None:
            await _pool.close()


app = FastAPI(
    default_response_class=DEFAULT_JSON_RESPONSE_CLASS,
    title="dibaso Core API",
    lifespan=lifespan,
)
register_exception_handlers(app)
app.add_middleware(
    RequestContextMiddleware,
    service_name=SERVICE_NAME,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_setting("DIBASO_UI_ALLOWED_ORIGINS", "https://app.dibaso.test").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
configure_http_security(app)
app.include_router(master_data_router)
app.include_router(customer_notes_extension_router)
app.include_router(customer_linkedin_extension_router)
app.include_router(customer_extension_bundle_router)
app.include_router(customer_vendor_bank_accounts_extension_router)
app.include_router(ui_action_flows_router)
app.include_router(session_api_router)
app.include_router(composition_router)
app.include_router(push_router)
app.include_router(collaboration_router)
app.include_router(settings_router)
app.include_router(workflow_router)


@app.get("/health")
@log_call("health")
async def health() -> dict:
    return {"status": "ok", "service": SERVICE_NAME, "threading": explain_threading_mode()}


@app.get("/metrics")
@log_call("metrics")
async def metrics():
    return metrics_response()


@app.get("/diagnostics/services")
@log_call("diagnostics_services")
async def diagnostics_services() -> dict:
    """Return availability status of all registered external services."""
    registry = ServiceRegistry.instance()
    results = await registry.probe_all()
    return {
        "services": {
            sid: {
                "enabled": registry.is_enabled(sid),
                "healthy": r.healthy,
                "version": r.version,
                "capabilities": r.capabilities,
                "latency_ms": r.latency_ms,
            }
            for sid, r in results.items()
        }
    }

    # Pattern for future Enterprise Core-dependent routes:
    #
    #   from dibaso_common.service_availability import require_service
    #
    #   @app.get("/v1/enterprise-core/search")
    #   @require_service("enterprise_core")
    #   async def ec_search(request: SearchRequest, ctx: SecurityContext = Depends(get_security_context)):
    #       return await _ec_client.search(request)


@app.get("/v1/items/{item_id}/inventory")
@log_call("get_inventory")
async def get_inventory(
    item_id: str,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict:
    if _pool is None:
        raise AppError("DB_NOT_READY")

    sql = """
    SELECT warehouse_id, COALESCE(SUM(quantity), 0) AS qty
    FROM core.inventory_ledger
    WHERE item_id = $1
    GROUP BY warehouse_id
    ORDER BY warehouse_id;
    """  # catalog: core.inventory_ledger/check_levels

    with start_named_span(
        "db.query.inventory_by_item",
        attributes={"db.operation": "select", "dibaso.entity": "inventory_ledger"},
    ):
        async with rls_connection(_pool, ctx) as conn:
            rows = await conn.fetch(sql, item_id)

    return {
        "tenant_id": str(ctx.tenant_id) if ctx.tenant_id else None,
        "item_id": item_id,
        "by_warehouse": [{"warehouse_id": r["warehouse_id"], "qty": str(r["qty"])} for r in rows],
    }


@app.get("/v1/finance/unpaid-invoices")
@log_call("unpaid_invoices")
async def unpaid_invoices(
    ctx: SecurityContext = Depends(get_security_context),
) -> dict:
    if _pool is None:
        raise AppError("DB_NOT_READY")

    sql = """
    SELECT invoice_id, customer_id, due_date, amount, currency, status
    FROM core.unpaid_invoices
    ORDER BY due_date ASC
    LIMIT 100;
    """  # catalog: core.invoice/unpaid_report

    with start_named_span(
        "db.query.unpaid_invoices",
        attributes={"db.operation": "select", "dibaso.entity": "unpaid_invoices"},
    ):
        async with rls_connection(_pool, ctx) as conn:
            rows = await conn.fetch(sql)

    return {
        "tenant_id": str(ctx.tenant_id) if ctx.tenant_id else None,
        "invoices": [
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


def _cpu_heavy(n: int) -> int:
    total = 0
    for i in range(2, n):
        prime = True
        for j in range(2, int(i**0.5) + 1):
            if i % j == 0:
                prime = False
                break
        if prime:
            total += i
    return total


@app.get("/v1/_debug/cpu-demo")
@log_call("cpu_demo")
async def cpu_demo(
    n: int = Query(10_000, ge=2, le=100_000),
    _ctx: SecurityContext = Depends(get_security_context),
) -> dict:
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(cpu_executor(), _cpu_heavy, n)
    return {"n": n, "result": result, "threading": explain_threading_mode()}


def main() -> None:
    import uvicorn

    uvicorn.run(
        "core_api.main:app",
        host="0.0.0.0",
        port=8010,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
