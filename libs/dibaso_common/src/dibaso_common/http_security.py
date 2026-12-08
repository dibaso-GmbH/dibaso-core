"""HTTPS redirect, trusted hosts and HSTS for services behind the TLS-terminating Caddy, configured once at startup."""

from starlette.applications import Starlette
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request
from starlette.responses import Response

from .observability import log_call
from .settings import get_setting


class HSTSMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, enabled: bool = False) -> None:
        super().__init__(app)
        self._enabled = enabled

    @log_call("dispatch")
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        if self._enabled:
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        return response


def configure_http_security(app: Starlette) -> None:
    if get_setting("DIBASO_ENFORCE_HTTPS_REDIRECT", "false").lower() == "true":
        app.add_middleware(HTTPSRedirectMiddleware)
    allowed_hosts = [
        h.strip() for h in get_setting("DIBASO_ALLOWED_HOSTS", "").split(",") if h.strip()
    ]
    if allowed_hosts:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)
    app.add_middleware(
        HSTSMiddleware, enabled=get_setting("DIBASO_HSTS_ENABLED", "false").lower() == "true"
    )
