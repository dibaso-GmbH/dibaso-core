"""Shared HTTP security middleware for HTTPS-aware FastAPI services.

Provides:
- HTTPS redirect (defense-in-depth behind Caddy TLS termination)
- Trusted host enforcement
- Optional HSTS header injection

All configuration is read from environment variables once at startup.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

import os

from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request
from starlette.responses import Response


class HSTSMiddleware(BaseHTTPMiddleware):
    """Conditionally add Strict-Transport-Security header.

    The enabled flag is read once at init time, not per-request.
    """

    def __init__(self, app, *, enabled: bool = False) -> None:
        super().__init__(app)
        self._enabled = enabled

    @log_call("dispatch")
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        if self._enabled:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response


def configure_http_security(app: FastAPI) -> None:
    """Apply shared HTTP security middleware.

    Reads all configuration from settings.toml / environment variables.
    """
    from .settings import get_setting

    if get_setting("DIBASO_ENFORCE_HTTPS_REDIRECT", "false").lower() == "true":
        app.add_middleware(HTTPSRedirectMiddleware)

    allowed_hosts = [
        h.strip()
        for h in get_setting("DIBASO_ALLOWED_HOSTS", "").split(",")
        if h.strip()
    ]
    if allowed_hosts:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)

    hsts_enabled = get_setting("DIBASO_HSTS_ENABLED", "false").lower() == "true"
    app.add_middleware(HSTSMiddleware, enabled=hsts_enabled)
