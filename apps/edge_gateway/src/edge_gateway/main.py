from __future__ import annotations

from contextlib import asynccontextmanager

from dibaso_common.errors import register_exception_handlers
from dibaso_common.http_security import configure_http_security
from dibaso_common.observability import (
    RequestContextMiddleware,
    configure_logging,
    init_tracing,
    log_call,
    metrics_response,
)
from dibaso_common.responses import DEFAULT_JSON_RESPONSE_CLASS
from dibaso_common.runtime.free_threading import explain_threading_mode
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.guardrails import enforce_safe_auth_configuration
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_setting
from fastapi import Depends, FastAPI

SERVICE_NAME = "edge-gateway"


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)
    yield


app = FastAPI(
    default_response_class=DEFAULT_JSON_RESPONSE_CLASS,
    title="dibaso Edge Gateway",
    lifespan=lifespan,
)
register_exception_handlers(app)
app.add_middleware(RequestContextMiddleware, service_name=SERVICE_NAME)
# edge-gateway is not publicly routed through Caddy yet, but wired
# for future-proofing. HTTPSRedirectMiddleware is harmless on internal-only traffic.
configure_http_security(app)


@app.get("/health")
@log_call("health")
async def health() -> dict:
    return {"status": "ok", "service": SERVICE_NAME, "threading": explain_threading_mode()}


@app.get("/metrics")
@log_call("metrics")
async def metrics():
    return metrics_response()


@app.post("/v1/robotics/dispatch")
@log_call("dispatch")
async def dispatch(body: dict, ctx: SecurityContext = Depends(get_security_context)) -> dict:
    return {
        "status": "stub",
        "tenant_id": str(ctx.tenant_id) if ctx.tenant_id else None,
        "task": body,
    }


def main() -> None:
    import uvicorn

    uvicorn.run(
        "edge_gateway.main:app",
        host="0.0.0.0",
        port=8050,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
