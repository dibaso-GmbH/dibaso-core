"""AppError, its HTTP status mapping and the FastAPI handlers that render the localised error envelope."""

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from .error_messages import resolve_message
from .locale import request_locale
from .observability import current_request_id, current_trace_id, log_call, redact_mapping

log = logging.getLogger("dibaso.errors")

_STATUS_BY_CODE = {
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
    "UI_LABEL_MISSING": 500,
    "EXT_INVALID_LIFECYCLE_TRANSITION": 409,
    "COMP_UNKNOWN_BUNDLE": 404,
    "SETTINGS_ACCOUNT_ACTION_FAILED": 502,
    "EC_CONNECTION_ERROR": 503,
    "SETTINGS_AUDIT_EMIT_FAILED": 500,
    "WF_SYSTEM_STEP_PURPOSE_MISSING": 422,
    "WF_SYSTEM_STEP_PURPOSE_UNKNOWN": 422,
    "WF_SYSTEM_STEP_PLATFORM_ONLY": 403,
    "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN": 409,
    "WF_APPROVAL_ROLE_REQUIRED": 403,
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
_STATUS_BY_SUFFIX = (
    (("WRONG_TENANT", "DENIED"), 403),
    (("NOT_FOUND",), 404),
    (("CONFLICT", "ALREADY_RESOLVED", "BLOCKED_BY_FK", "DIVERGED"), 409),
    (("EXPIRED",), 410),
    (("HISTORY_PROTECTED", "SOFT_HARD_MISMATCH", "CASCADE_TOO_DEEP"), 500),
    (("UNAVAILABLE", "NOT_READY", "NOT_INITIALIZED", "NOT_CONFIGURED"), 503),
    (("TIMEOUT",), 504),
)


@dataclass(slots=True)
class AppError(Exception):
    """Error identified by a catalog code; *message* defaults to the English template filled from *meta*."""

    code: str
    message: str = ""
    meta: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.message:
            self.message = resolve_message(self.code, **(self.meta or {}))

    def resolved(self, locale: str | None = None) -> str:
        return resolve_message(self.code, locale=locale or "en-US", **(self.meta or {}))

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


def app_error_status_code(exc: AppError) -> int:
    code = exc.code.upper()
    if code in _STATUS_BY_CODE:
        return _STATUS_BY_CODE[code]
    if code.startswith("AUTH_"):
        return 403 if code.endswith("FORBIDDEN") else 401
    return next(
        (status for suffixes, status in _STATUS_BY_SUFFIX if code.endswith(suffixes)),
        500 if code.startswith("INTERNAL_") or "CORRUPTED" in code else 400,
    )


def _error_response(
    request: Request,
    status: int,
    code: str,
    message: Callable[[str], str],
    meta: Mapping[str, Any],
) -> JSONResponse:
    request_id = getattr(request.state, "request_id", None) or current_request_id()
    trace_id = getattr(request.state, "trace_id", None) or current_trace_id()
    locale = request_locale(request.headers)
    error = {"code": code, "message": message(locale), "meta": meta, "locale": locale}
    response = JSONResponse(
        status_code=status,
        content={"error": error | {"request_id": request_id, "trace_id": trace_id}},
    )
    if request_id:
        response.headers["x-request-id"] = request_id
    if trace_id:
        response.headers["x-dibaso-trace-id"] = trace_id
    return response


@log_call("app_error_handler")
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    status = app_error_status_code(exc)
    meta = redact_mapping(dict(exc.meta or {}), mode="mask", preview_chars=8)
    response = _error_response(request, status, exc.code, exc.resolved, meta)
    log.warning(
        "app_error",
        extra={
            "event": "app_error",
            "status_code": status,
            "payload": {
                "code": exc.code,
                "request_id": response.headers.get("x-request-id"),
                "trace_id": response.headers.get("x-dibaso-trace-id"),
            },
        },
    )
    return response


@log_call("unhandled_exception_handler")
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    response = _error_response(
        request, 500, "INTERNAL_UNEXPECTED", partial(resolve_message, "INTERNAL_UNEXPECTED"), {}
    )
    log.exception("unhandled_error", extra={"event": "unhandled_error", "status_code": 500})
    return response


async def _http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    if exc.status_code == 404:
        return await app_error_handler(request, AppError("NOT_FOUND"))
    return _error_response(
        request,
        exc.status_code,
        "HTTP_ERROR",
        lambda locale: str(exc.detail) if exc.detail else resolve_message("HTTP_ERROR", locale),
        {"status_code": exc.status_code},
    )


async def _validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_response(
        request,
        422,
        "VALIDATION_FAILED",
        partial(resolve_message, "VALIDATION_FAILED"),
        {"errors": exc.errors()},
    )


def register_exception_handlers(app: Any) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(HTTPException, _http_exception_handler)
    app.add_exception_handler(RequestValidationError, _validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
