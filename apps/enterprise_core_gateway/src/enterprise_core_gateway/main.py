"""enterprise_core_gateway — optional authenticated facade that delegates to EnterpriseCoreClient."""

from contextlib import asynccontextmanager, suppress

from dibaso_common.errors import AppError, app_error_handler, register_exception_handlers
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
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_enterprise_core_contracts import (
    CapabilitySet,
    DocumentIngestRequest,
    DocumentIngestResponse,
    EnterpriseCoreBoundaryError,
    EvidenceResponse,
    SearchRequest,
    SearchResponse,
)
from fastapi import Depends, FastAPI, Request

SERVICE_NAME = "enterprise-core-gateway"

_client: EnterpriseCoreClient | None = None


@asynccontextmanager
@log_call("lifespan")
async def lifespan(app: FastAPI):
    enforce_safe_auth_configuration()
    configure_logging(SERVICE_NAME)
    init_tracing(SERVICE_NAME)
    global _client
    _client = EnterpriseCoreClient(EnterpriseCoreConfig.from_env())
    try:
        yield
    finally:
        await _client.close()
        _client = None


app = FastAPI(
    default_response_class=DEFAULT_JSON_RESPONSE_CLASS,
    title="dibaso Enterprise Core Gateway",
    lifespan=lifespan,
)
register_exception_handlers(app)
app.add_middleware(RequestContextMiddleware, service_name=SERVICE_NAME)
configure_http_security(app)


@app.exception_handler(EnterpriseCoreBoundaryError)
async def boundary_error_handler(request: Request, exc: EnterpriseCoreBoundaryError):
    return await app_error_handler(request, AppError(exc.code))


def _get_client() -> EnterpriseCoreClient:
    if _client is None:
        raise AppError("EC_CLIENT_NOT_INITIALIZED")
    return _client


@app.get("/health")
@log_call("health")
async def health() -> dict:
    client = _get_client()
    upstream_healthy = False
    with suppress(Exception):
        upstream_healthy = (await client.health()).status == "ok"
    return {
        "status": "ok" if upstream_healthy else "degraded",
        "service": SERVICE_NAME,
        "threading": explain_threading_mode(),
        "upstream_healthy": upstream_healthy,
    }


@app.get("/metrics")
@log_call("metrics")
async def metrics():
    return metrics_response()


@app.get("/v1/capabilities")
@log_call("capabilities")
async def capabilities(ctx: SecurityContext = Depends(get_security_context)) -> CapabilitySet:
    return await _get_client().capabilities()


@app.post("/v1/search")
@log_call("search")
async def search(
    request: SearchRequest, ctx: SecurityContext = Depends(get_security_context)
) -> SearchResponse:
    return await _get_client().search(request)


@app.post("/v1/documents/ingest")
@log_call("ingest_document")
async def ingest_document(
    request: DocumentIngestRequest, ctx: SecurityContext = Depends(get_security_context)
) -> DocumentIngestResponse:
    return await _get_client().ingest(request)


@app.get("/v1/evidence/{document_id}")
@log_call("evidence")
async def evidence(
    document_id: str, ctx: SecurityContext = Depends(get_security_context)
) -> EvidenceResponse:
    return await _get_client().evidence(document_id)


def main() -> None:
    import uvicorn

    uvicorn.run(
        "enterprise_core_gateway.main:app",
        host="0.0.0.0",
        port=8040,
        log_level=get_setting("DIBASO_LOG_LEVEL", "info").lower(),
        proxy_headers=True,
        forwarded_allow_ips=get_setting("DIBASO_TRUSTED_PROXY_IPS", "*"),
    )


if __name__ == "__main__":
    main()
