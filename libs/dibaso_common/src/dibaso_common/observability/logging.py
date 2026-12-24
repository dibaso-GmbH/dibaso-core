"""Root logging setup: one JSON line per record with redacted payloads, written by the Rust formatter when the module is installed and with the same text by the Python formatter otherwise."""

import json
import logging
import math
import operator
import sys
from contextlib import suppress
from datetime import UTC, datetime
from functools import partial

from .config import load_observability_config
from .context import current_request_context
from .redaction import redact_mapping

try:
    import dibaso_rust  # type: ignore[import-not-found]

    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False

_dumps = partial(json.dumps, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def format_json_log_record(
    *,
    timestamp: str,
    level: str,
    logger_name: str,
    event: str,
    message: str,
    service: str,
    version: str,
    environment: str,
    request_id: str | None = None,
    trace_id: str | None = None,
    route: str | None = None,
    method: str | None = None,
    principal_type: str | None = None,
    status_code: int | None = None,
    duration_ms: float | None = None,
    payload: str | None = None,
    exc_info: str | None = None,
) -> str:
    """The text of dibaso_rust.format_json_log_record for a payload that json.dumps wrote: a payload that is not JSON is dropped, a status code outside u16 raises OverflowError, duration_ms is written as serde_json writes an f64."""
    if status_code is not None:
        status_code = operator.index(status_code)
        if not 0 <= status_code <= 0xFFFF:
            raise OverflowError(status_code)
    text = _dumps(
        {
            "timestamp": timestamp,
            "level": level,
            "logger": logger_name,
            "event": event,
            "message": message,
            "service": service,
            "version": version,
            "environment": environment,
            "request_id": request_id,
            "trace_id": trace_id,
            "route": route,
            "method": method,
            "principal_type": principal_type,
            "status_code": status_code,
        }
    )[:-1]
    number = "null"
    if duration_ms is not None and math.isfinite(duration := float(duration_ms)):
        mantissa, _, exponent = repr(duration).partition("e")
        if not exponent:
            number = mantissa
        elif int(exponent) == -5:
            sign, digits = ("-", mantissa[1:]) if mantissa[0] == "-" else ("", mantissa)
            number = f"{sign}0.0000{digits.replace('.', '')}"
        else:
            number = f"{mantissa}e{int(exponent):+d}"
    text += f',"duration_ms":{number}'
    if payload is not None:
        with suppress(ValueError):
            text += f',"payload":{_dumps(json.loads(payload))}'
    if exc_info is not None:
        text += f',"exc_info":{_dumps(exc_info)}'
    return text + "}"


class DibasoJsonFormatter(logging.Formatter):
    def __init__(self, *, service_name: str) -> None:
        super().__init__()
        self._cfg = load_observability_config(service_name)

    def format(self, record: logging.LogRecord) -> str:
        ctx = current_request_context()
        extra_payload = getattr(record, "payload", None)
        payload_str = None
        if isinstance(extra_payload, dict):
            redacted = redact_mapping(
                extra_payload,
                mode=self._cfg.log_redaction_mode,
                preview_chars=self._cfg.log_safe_preview_chars,
            )
            payload_str = json.dumps(redacted, ensure_ascii=False)

        render = dibaso_rust.format_json_log_record if _RUST else format_json_log_record
        return render(
            timestamp=datetime.now(UTC).isoformat(),
            level=record.levelname,
            logger_name=record.name,
            event=getattr(record, "event", "log"),
            message=record.getMessage(),
            service=self._cfg.service_name,
            version=self._cfg.service_version,
            environment=self._cfg.service_env,
            request_id=ctx.request_id if ctx else None,
            trace_id=ctx.trace_id if ctx else None,
            route=ctx.route if ctx else None,
            method=ctx.method if ctx else None,
            principal_type=ctx.principal_type if ctx else None,
            status_code=getattr(record, "status_code", None),
            duration_ms=getattr(record, "duration_ms", None),
            payload=payload_str,
            exc_info=self.formatException(record.exc_info) if record.exc_info else None,
        )


def configure_logging(service_name: str) -> None:
    cfg = load_observability_config(service_name)
    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(cfg.log_level)
    handler = logging.StreamHandler(sys.stdout)
    if cfg.emit_json_logs:
        handler.setFormatter(DibasoJsonFormatter(service_name=service_name))
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s [%(message)s]"))
    root.addHandler(handler)
