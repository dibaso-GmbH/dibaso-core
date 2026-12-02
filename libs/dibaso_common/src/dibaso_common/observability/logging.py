from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime

import dibaso_rust

from .config import load_observability_config
from .context import current_request_context
from .redaction import redact_mapping


class DibasoJsonFormatter(logging.Formatter):
    def __init__(self, *, service_name: str) -> None:
        super().__init__()
        self._cfg = load_observability_config(service_name)

    def format(self, record: logging.LogRecord) -> str:
        ctx = current_request_context()

        # Prepare payload
        extra_payload = getattr(record, "payload", None)
        payload_str = None
        if isinstance(extra_payload, dict):
            redacted = redact_mapping(
                extra_payload,
                mode=self._cfg.log_redaction_mode,
                preview_chars=self._cfg.log_safe_preview_chars,
            )
            # Serialize individually to pass as string, avoiding PyO3 mapping overhead
            payload_str = json.dumps(redacted, ensure_ascii=False)

        exc_str = None
        if record.exc_info:
            exc_str = self.formatException(record.exc_info)

        return dibaso_rust.format_json_log_record(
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
            exc_info=exc_str,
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
