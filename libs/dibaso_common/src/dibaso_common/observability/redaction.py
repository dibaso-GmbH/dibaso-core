from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

try:
    import dibaso_rust  # type: ignore[import-not-found]

    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False

SENSITIVE_KEYS = {
    "authorization",
    "api_key",
    "x-api-key",
    "push_auth_secret",
    "auth_secret",
    "p256dh",
    "prompt",
    "response_body",
    "iban",
    "iban_normalized",
    "secret",
    "password",
    "token",
}


def _mask_text(value: str, preview: int = 4) -> str:
    if len(value) <= preview:
        return "*" * len(value)
    return value[:preview] + "…" + "*" * max(4, len(value) - preview)


def redact_value(key: str | None, value: Any, *, mode: str = "mask", preview_chars: int = 4) -> Any:
    key_l = (key or "").lower()
    if key_l in SENSITIVE_KEYS:
        if value is None:
            return None
        if mode == "drop":
            return "[REDACTED]"
        return _mask_text(str(value), preview_chars)
    if isinstance(value, Mapping):
        return {
            k: redact_value(str(k), v, mode=mode, preview_chars=preview_chars)
            for k, v in value.items()
        }
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact_value(None, item, mode=mode, preview_chars=preview_chars) for item in value]
    return value


def redact_mapping(
    payload: Mapping[str, Any], *, mode: str = "mask", preview_chars: int = 4
) -> dict[str, Any]:
    """Redact sensitive keys.

    Tries to delegate to the Rust binding for large payloads (≥ 8 keys);
    falls back to the pure-Python implementation when the payload is small
    (PyO3 marshalling overhead dominates) or contains non-JSON-serialisable
    values.
    """
    if _RUST and len(payload) >= 8:
        try:
            raw = json.dumps(dict(payload), ensure_ascii=False, default=str)
            out = dibaso_rust.redact_json(raw, sorted(SENSITIVE_KEYS), mode, preview_chars)
            return json.loads(out)
        except TypeError, ValueError:
            pass
    return {
        k: redact_value(str(k), v, mode=mode, preview_chars=preview_chars)
        for k, v in payload.items()
    }
