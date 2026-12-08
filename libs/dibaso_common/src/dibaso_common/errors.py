from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse

from dibaso_common.observability import log_call

from .observability import current_request_id, current_trace_id, redact_mapping

log = logging.getLogger("dibaso.errors")


@dataclass(slots=True)
class AppError(Exception):
    """Structured application error.

    *code* and *meta* are the canonical state. The human-readable text is
    resolved on demand from the error-message catalog via :meth:`resolved`,
    in the request locale, by the exception handlers. For backward
    compatibility *message* is still populated at construction time in the
    default locale when omitted; callers should prefer reading ``code`` and
    calling ``resolved(locale)`` at the boundary.
    """

    code: str
    message: str = ""
    meta: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.message:
            from .error_messages import resolve_message

            object.__setattr__(
                self,
                "message",
                resolve_message(self.code, **(dict(self.meta) if self.meta else {})),
            )

    def resolved(self, locale: str | None = None) -> str:
        """Resolve the message in *locale* from the catalog (code + meta)."""
        from .error_messages import resolve_message

        return resolve_message(
            self.code, locale=locale or "en-US", **(dict(self.meta) if self.meta else {})
        )

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code}: {self.message}"


def _request_locale(request: Request) -> str:
    """Resolve the request locale for error envelopes.

    Order: a locale stashed on ``request.state`` (set by security deps),
    then the ``X-Locale`` header, then ``Accept-Language`` negotiation,
    then ``en-US``. Imports are lazy to keep this module import-light.
    """
    state_locale = getattr(getattr(request, "state", object()), "locale", None)
    if isinstance(state_locale, str) and state_locale:
        return state_locale
    try:
        from .locale import DEFAULT_LOCALE_CODE, get_locale_config, parse_accept_language
    except Exception:  # pragma: no cover - locale package always present
        return "en-US"
    headers = getattr(request, "headers", None)
    explicit = headers.get("x-locale") if headers is not None else None
    if explicit:
        return get_locale_config(explicit).code
    accept = headers.get("accept-language") if headers is not None else None
    if accept:
        for tag in parse_accept_language(accept):
            cfg = get_locale_config(tag)
            if cfg.code != DEFAULT_LOCALE_CODE or tag.split("-")[0].lower() == cfg.language:
                return cfg.code
    return DEFAULT_LOCALE_CODE


def app_error_status_code(exc: AppError) -> int:
    code = exc.code.upper()
    # Explicit overrides for entity UI runtime codes (see _devel/010_execution_plan.yaml §5).
    _EXPLICIT: dict[str, int] = {
        "ENTITY_UNKNOWN": 404,
        "ENTITY_FORBIDDEN": 403,
        "PK_RENAME_NOT_ENABLED": 400,
        "PK_RENAME_FK_NOT_DEFERRABLE": 500,
        "PK_RENAME_TARGET_EXISTS": 409,
        "PK_RENAME_CROSS_TENANT_FORBIDDEN": 403,
        "BUSINESS_KEY_TAKEN": 409,
        "ETAG_MISMATCH": 409,
        "ETAG_MISSING": 428,
        "SETTINGS_RATE_LIMITED": 429,
        "UI_TELEMETRY_RATE_LIMITED": 429,
        "EXT_INVALID_LIFECYCLE_TRANSITION": 409,
        "SETTINGS_ACCOUNT_ACTION_FAILED": 502,
        "EC_CONNECTION_ERROR": 503,
        "SETTINGS_AUDIT_EMIT_FAILED": 500,
        "WF_SYSTEM_STEP_PURPOSE_MISSING": 422,
        "WF_SYSTEM_STEP_PURPOSE_UNKNOWN": 422,
        "WF_SYSTEM_STEP_PLATFORM_ONLY": 403,
        "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN": 409,
        "EXT_APPROVAL_RUN_START_FAILED": 500,
        "WF_ROBOT_TARGET_UNRESOLVED": 422,
        "WF_ROBOT_DISPATCH_FAILED": 502,
        "WF_ROBOT_CALLBACK_CONFLICT": 409,
        "WF_ROBOT_CALLBACK_SIGNATURE_INVALID": 403,
        "WF_LOOP_BODY_UNSUPPORTED": 422,
        "WF_AGENT_TOOL_BUDGET_EXCEEDED": 422,
        "WF_AGENT_TOOL_NOT_ALLOWED": 403,
        "WF_AGENT_OUTPUT_INVALID": 422,
        "WF_AGENT_EGRESS_FORBIDDEN": 403,
        "WF_AGENT_SHELL_COMMAND_NOT_ALLOWED": 403,
        "WF_AGENT_SHELL_SANDBOX_FAILED": 500,
        "WF_AGENT_SHELL_TIMEOUT": 504,
    }
    if code in _EXPLICIT:
        return _EXPLICIT[code]
    # Auth hierarchy
    if code.startswith("AUTH_"):
        return 403 if code.endswith("FORBIDDEN") else 401
    # Forbidden / access denied
    if code.endswith("WRONG_TENANT") or code.endswith("DENIED"):
        return 403
    # Not found
    if code.endswith("NOT_FOUND"):
        return 404
    # Conflict / already resolved / blocked-by-FK / preview-diverged
    if (
        code.endswith("CONFLICT")
        or code.endswith("ALREADY_RESOLVED")
        or code.endswith("BLOCKED_BY_FK")
        or code.endswith("DIVERGED")
    ):
        return 409
    # Gone — preview tokens expire / are consumed
    if code.endswith("EXPIRED"):
        return 410
    # Internal invariants that should never trip in production
    if (
        code.endswith("HISTORY_PROTECTED")
        or code.endswith("SOFT_HARD_MISMATCH")
        or code.endswith("CASCADE_TOO_DEEP")
        or code == "UI_LABEL_MISSING"
    ):
        return 500
    # Unavailable / not ready / not configured / not initialized
    if (
        code.endswith("UNAVAILABLE")
        or code.endswith("NOT_READY")
        or code.endswith("NOT_INITIALIZED")
        or code.endswith("NOT_CONFIGURED")
    ):
        return 503
    # Timeout
    if code.endswith("TIMEOUT"):
        return 504
    # Internal server errors
    if code.startswith("INTERNAL_") or "CORRUPTED" in code:
        return 500
    # Default: bad request
    return 400


@log_call("app_error_handler")
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    request_id = (
        getattr(getattr(request, "state", object()), "request_id", None) or current_request_id()
    )
    trace_id = getattr(getattr(request, "state", object()), "trace_id", None) or current_trace_id()
    locale = _request_locale(request)
    safe_meta = redact_mapping(dict(exc.meta or {}), mode="mask", preview_chars=8)
    body = {
        "error": {
            "code": exc.code,
            "message": exc.resolved(locale),
            "meta": safe_meta,
            "locale": locale,
            "request_id": request_id,
            "trace_id": trace_id,
        }
    }
    response = JSONResponse(status_code=app_error_status_code(exc), content=body)
    if request_id:
        response.headers["x-request-id"] = request_id
    if trace_id:
        response.headers["x-dibaso-trace-id"] = trace_id
    log.warning(
        "app_error",
        extra={
            "event": "app_error",
            "status_code": app_error_status_code(exc),
            "payload": {"code": exc.code, "request_id": request_id, "trace_id": trace_id},
        },
    )
    return response


@log_call("unhandled_exception_handler")
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = (
        getattr(getattr(request, "state", object()), "request_id", None) or current_request_id()
    )
    trace_id = getattr(getattr(request, "state", object()), "trace_id", None) or current_trace_id()
    locale = _request_locale(request)
    err = AppError("INTERNAL_UNEXPECTED")
    body = {
        "error": {
            "code": err.code,
            "message": err.resolved(locale),
            "meta": {},
            "locale": locale,
            "request_id": request_id,
            "trace_id": trace_id,
        }
    }
    response = JSONResponse(status_code=500, content=body)
    if request_id:
        response.headers["x-request-id"] = request_id
    if trace_id:
        response.headers["x-dibaso-trace-id"] = trace_id
    log.exception("unhandled_error", extra={"event": "unhandled_error", "status_code": 500})
    return response


def register_exception_handlers(app: Any) -> None:
    from fastapi.exceptions import RequestValidationError
    from starlette.exceptions import HTTPException as StarletteHTTPException

    async def _http_exception_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        # Wrap default HTTP exceptions (notably 404) into the AppError envelope.
        if exc.status_code == 404:
            return await app_error_handler(request, AppError("NOT_FOUND"))
        # For other HTTPException codes, mirror status but use a generic envelope.
        request_id = (
            getattr(getattr(request, "state", object()), "request_id", None) or current_request_id()
        )
        trace_id = (
            getattr(getattr(request, "state", object()), "trace_id", None) or current_trace_id()
        )
        locale = _request_locale(request)
        from .error_messages import resolve_message

        body = {
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail)
                if exc.detail
                else resolve_message("HTTP_ERROR", locale=locale),
                "meta": {"status_code": exc.status_code},
                "locale": locale,
                "request_id": request_id,
                "trace_id": trace_id,
            }
        }
        response = JSONResponse(status_code=exc.status_code, content=body)
        if request_id:
            response.headers["x-request-id"] = request_id
        if trace_id:
            response.headers["x-dibaso-trace-id"] = trace_id
        return response

    async def _validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # Wrap pydantic validation errors into AppError('VALIDATION_FAILED').
        try:
            errors_payload = exc.errors()
        except Exception:
            errors_payload = []
        wrapped = AppError("VALIDATION_FAILED", meta={"errors": errors_payload})
        # Force 422 to preserve client semantics.
        request_id = (
            getattr(getattr(request, "state", object()), "request_id", None) or current_request_id()
        )
        trace_id = (
            getattr(getattr(request, "state", object()), "trace_id", None) or current_trace_id()
        )
        locale = _request_locale(request)
        body = {
            "error": {
                "code": wrapped.code,
                "message": wrapped.resolved(locale),
                "meta": {"errors": errors_payload},
                "locale": locale,
                "request_id": request_id,
                "trace_id": trace_id,
            }
        }
        response = JSONResponse(status_code=422, content=body)
        if request_id:
            response.headers["x-request-id"] = request_id
        if trace_id:
            response.headers["x-dibaso-trace-id"] = trace_id
        return response

    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(StarletteHTTPException, _http_exception_handler)
    app.add_exception_handler(RequestValidationError, _validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
