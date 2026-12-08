from __future__ import annotations

import asyncio
import contextlib
import logging
from contextlib import asynccontextmanager
from datetime import date, timedelta

from dibaso_common.db.pool import create_pool, load_database_dsn
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import register_exception_handlers
from dibaso_common.http_security import configure_http_security
from dibaso_common.observability import (
    RequestContextMiddleware,
    configure_logging,
    init_tracing,
    log_call,
    metrics_response,
    record_worker_heartbeat,
    start_named_span,
)
from dibaso_common.responses import DEFAULT_JSON_RESPONSE_CLASS
from dibaso_common.runtime.executors import cpu_executor
from dibaso_common.runtime.free_threading import explain_threading_mode
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_int, get_setting
from fastapi import FastAPI

SERVICE_NAME = "job-worker"
log = logging.getLogger(SERVICE_NAME)
_pool = None
_heartbeat_task: asyncio.Task | None = None
_collab_poll_task: asyncio.Task | None = None
_wf_trigger_task: asyncio.Task | None = None
_wf_task_loop_task: asyncio.Task | None = None
_wf_timeout_task: asyncio.Task | None = None
_ref_address_task: asyncio.Task | None = None


def _demo_cpu_work(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total


async def _check_overdue_invoices(pool, ctx: SecurityContext) -> int:
    if ctx.tenant_id is None:
        from uuid import UUID

        ctx = SecurityContext(
            subject=ctx.subject,
            tenant_id=UUID("00000000-0000-0000-0000-000000000001"),
            principal_id=None,
            principal_type=ctx.principal_type,
            roles=ctx.roles,
            claims=ctx.claims,
        )
    sql = """
    SELECT COUNT(*) AS c
    FROM core.unpaid_invoices
    WHERE due_date < $1 AND status = 'OVERDUE';
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, date.today())
    return int(row["c"]) if row else 0


async def _run_cpu_demo() -> int:
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(cpu_executor(), _demo_cpu_work, 500_000)


@log_call("heartbeat_loop")
async def heartbeat_loop() -> None:
    global _pool
    assert _pool is not None
    ctx = SecurityContext(
        subject="worker",
        tenant_id=None,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )
    while True:
        start = asyncio.get_running_loop().time()
        status = "ok"
        try:
            with start_named_span("worker.heartbeat", attributes={"service.name": SERVICE_NAME}):
                async with asyncio.TaskGroup() as tg:
                    overdue_task = tg.create_task(_check_overdue_invoices(_pool, ctx))
                    cpu_task = tg.create_task(_run_cpu_demo())
                overdue = overdue_task.result()
                cpu_result = cpu_task.result()
                if overdue > 0:
                    log.warning(
                        "worker_overdue_detected",
                        extra={"event": "worker_overdue_detected", "payload": {"count": overdue}},
                    )
                log.info(
                    "worker_cpu_demo",
                    extra={"event": "worker_cpu_demo", "payload": {"value": cpu_result}},
                )
        except Exception:
            status = "error"
            log.exception("worker_heartbeat_failed", extra={"event": "worker_heartbeat_failed"})
        finally:
            record_worker_heartbeat(service=SERVICE_NAME, status=status)
            elapsed = asyncio.get_running_loop().time() - start
            log.info(
                "worker_heartbeat_complete",
                extra={
                    "event": "worker_heartbeat_complete",
                    "duration_ms": round(elapsed * 1000.0, 3),
                    "status_code": 200 if status == "ok" else 500,
                },
            )
        await asyncio.sleep(float(get_setting("DIBASO_HEARTBEAT_SECONDS", "15")))


@log_call("collab_poll_loop")
async def collab_poll_loop() -> None:
    """Poll for pending collaboration events and fan them out."""
    from job_worker.collaboration_jobs import (
        deliver_push_notifications,
        expire_delivery_attempts,
        fanout_notification_event,
    )

    global _pool
    assert _pool is not None

    poll_interval = float(get_setting("DIBASO_COLLAB_POLL_SECONDS", "5"))
    retention = timedelta(days=get_int("DIBASO_COLLAB_ATTEMPT_RETENTION_DAYS", 30))
    next_cleanup = 0.0
    ctx = SecurityContext(
        subject="worker",
        tenant_id=None,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )

    while True:
        try:
            # Find unprocessed notification events (those with no inbox rows yet)
            sql = """
            SELECT ne.event_id, ne.tenant_id
            FROM collab.notification_event ne
            WHERE NOT EXISTS (
                SELECT 1 FROM collab.notification_inbox ni WHERE ni.event_id = ne.event_id
            )
            ORDER BY ne.time ASC
            LIMIT 10
            """
            from dibaso_common.db.rls import rls_connection

            async with rls_connection(_pool, ctx) as conn:
                rows = await conn.fetch(sql)

            for row in rows:
                with start_named_span(
                    "worker.collab_fanout", attributes={"service.name": SERVICE_NAME}
                ):
                    await fanout_notification_event(_pool, row["event_id"], row["tenant_id"])

            # Attempt push delivery for each active tenant
            sql_tenants = """
            SELECT DISTINCT tenant_id FROM collab.notification_inbox WHERE delivery_state = 'PENDING' LIMIT 10
            """
            async with rls_connection(_pool, ctx) as conn:
                tenants = await conn.fetch(sql_tenants)
            for t in tenants:
                with start_named_span(
                    "worker.collab_push", attributes={"service.name": SERVICE_NAME}
                ):
                    await deliver_push_notifications(_pool, t["tenant_id"])

            if asyncio.get_running_loop().time() >= next_cleanup:
                await expire_delivery_attempts(_pool, retention)
                next_cleanup = asyncio.get_running_loop().time() + 3600

        except Exception:
            log.exception("collab_poll_failed", extra={"event": "collab_poll_failed"})

        await asyncio.sleep(poll_interval)


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)
    global \
        _pool, \
        _heartbeat_task, \
        _collab_poll_task, \
        _wf_trigger_task, \
        _wf_task_loop_task, \
        _wf_timeout_task, \
        _ref_address_task
    dsn = load_database_dsn()
    _pool = await create_pool(dsn, min_size=1, max_size=5)
    _heartbeat_task = asyncio.create_task(heartbeat_loop(), name="worker-heartbeat")
    _collab_poll_task = asyncio.create_task(collab_poll_loop(), name="worker-collab-poll")

    # Register extension-approval system-step handlers. This is the single seam
    # that couples the workflow engine to dibaso_composition (plan 170 C1).
    from dibaso_composition.workflow_steps import register_handlers as register_extension_steps

    from job_worker.reference_address_jobs import reference_address_loop
    from job_worker.workflow_jobs import (
        workflow_ready_task_loop,
        workflow_timeout_sweeper_loop,
        workflow_trigger_loop,
    )

    register_extension_steps()

    # Register the read-only agent web tools (plan 170 H2). Egress is gated by
    # the per-tenant allowlist (WF_AGENT_EGRESS_FORBIDDEN).
    from dibaso_composition.agent_web_tools import register_web_tools

    register_web_tools()

    # Register the sandboxed shell.run tool (plan 170 H3). It is registered with
    # a gVisor-gated DockerSandboxRunner but fails closed (WF_AGENT_SHELL_SANDBOX_FAILED)
    # until the runsc runtime is provisioned on the worker node.
    from dibaso_composition.sandbox import DockerSandboxRunner
    from dibaso_composition.sandbox.shell_tool import register_shell_tool

    register_shell_tool(DockerSandboxRunner())

    _wf_trigger_task = asyncio.create_task(workflow_trigger_loop(_pool), name="worker-wf-trigger")
    _wf_task_loop_task = asyncio.create_task(
        workflow_ready_task_loop(_pool), name="worker-wf-tasks"
    )
    _wf_timeout_task = asyncio.create_task(
        workflow_timeout_sweeper_loop(_pool), name="worker-wf-timeout"
    )
    _ref_address_task = asyncio.create_task(
        reference_address_loop(_pool), name="worker-reference-addresses"
    )
    try:
        yield
    finally:
        for task in (
            _heartbeat_task,
            _collab_poll_task,
            _wf_trigger_task,
            _wf_task_loop_task,
            _wf_timeout_task,
            _ref_address_task,
        ):
            if task:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
        if _pool is not None:
            await _pool.close()
            _pool = None


app = FastAPI(
    default_response_class=DEFAULT_JSON_RESPONSE_CLASS, title="dibaso Job Worker", lifespan=lifespan
)
register_exception_handlers(app)
app.add_middleware(RequestContextMiddleware, service_name=SERVICE_NAME)
configure_http_security(app)


@app.get("/health")
@log_call("health")
async def health() -> dict:
    return {"status": "ok", "service": SERVICE_NAME, "threading": explain_threading_mode()}


@app.get("/metrics")
@log_call("metrics")
async def metrics():
    return metrics_response()


def main() -> None:
    import uvicorn

    uvicorn.run(
        "job_worker.main:app",
        host="0.0.0.0",
        port=8060,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
