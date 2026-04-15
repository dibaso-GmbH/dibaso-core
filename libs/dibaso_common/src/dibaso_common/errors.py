from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping
import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from .observability import current_request_id, current_trace_id, redact_mapping

log = logging.getLogger('dibaso.errors')


@dataclass(slots=True)
class AppError(Exception):
    """Structured application error.

    When *message* is omitted the human-readable text is resolved
    automatically from the error-message catalog using *code* and any
    keyword entries in *meta* as template parameters.
    """

    code: str
    message: str = ""
    meta: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.message:
            from .error_messages import resolve_message
            object.__setattr__(self, 'message', resolve_message(self.code, **(dict(self.meta) if self.meta else {})))

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code}: {self.message}"


def app_error_status_code(exc: AppError) -> int:
    code = exc.code.upper()
    # Auth hierarchy
    if code.startswith('AUTH_'):
        return 403 if code.endswith('FORBIDDEN') else 401
    # Forbidden / access denied
    if code.endswith('WRONG_TENANT') or code.endswith('DENIED'):
        return 403
    # Not found
    if code.endswith('NOT_FOUND'):
        return 404
    # Conflict / already resolved
    if code.endswith('CONFLICT') or code.endswith('ALREADY_RESOLVED'):
        return 409
    # Unavailable / not ready / not configured / not initialized
    if (code.endswith('UNAVAILABLE') or code.endswith('NOT_READY')
            or code.endswith('NOT_INITIALIZED') or code.endswith('NOT_CONFIGURED')):
        return 503
    # Timeout
    if code.endswith('TIMEOUT'):
        return 504
    # Internal server errors
    if code.startswith('INTERNAL_') or 'CORRUPTED' in code:
        return 500
    # Default: bad request
    return 400


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    request_id = getattr(getattr(request, 'state', object()), 'request_id', None) or current_request_id()
    trace_id = getattr(getattr(request, 'state', object()), 'trace_id', None) or current_trace_id()
    safe_meta = redact_mapping(dict(exc.meta or {}), mode='mask', preview_chars=8)
    body = {
        'error': {
            'code': exc.code,
            'message': exc.message,
            'meta': safe_meta,
            'request_id': request_id,
            'trace_id': trace_id,
        }
    }
    response = JSONResponse(status_code=app_error_status_code(exc), content=body)
    if request_id:
        response.headers['x-request-id'] = request_id
    if trace_id:
        response.headers['x-dibaso-trace-id'] = trace_id
    log.warning('app_error', extra={'event': 'app_error', 'status_code': app_error_status_code(exc), 'payload': {'code': exc.code, 'request_id': request_id, 'trace_id': trace_id}})
    return response


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(getattr(request, 'state', object()), 'request_id', None) or current_request_id()
    trace_id = getattr(getattr(request, 'state', object()), 'trace_id', None) or current_trace_id()
    body = {
        'error': {
            'code': 'INTERNAL_ERROR',
            'message': 'An unexpected error occurred.',
            'meta': {},
            'request_id': request_id,
            'trace_id': trace_id,
        }
    }
    response = JSONResponse(status_code=500, content=body)
    if request_id:
        response.headers['x-request-id'] = request_id
    if trace_id:
        response.headers['x-dibaso-trace-id'] = trace_id
    log.exception('unhandled_error', extra={'event': 'unhandled_error', 'status_code': 500})
    return response


def register_exception_handlers(app: Any) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
