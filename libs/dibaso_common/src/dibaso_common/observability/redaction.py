"""Masks or drops values under sensitive keys before they reach logs, spans or error envelopes; a value that is not a JSON type becomes text."""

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


def _mask_text(value: str, preview: int) -> str:
    if len(value) <= preview:
        return "*" * len(value)
    return value[:preview] + "…" + "*" * max(4, len(value) - preview)


def redact_value(key: str | None, value: Any, *, mode: str = "mask", preview_chars: int = 4) -> Any:
    if (key or "").lower() in SENSITIVE_KEYS:
        if value is None:
            return None
        return "[REDACTED]" if mode == "drop" else _mask_text(str(value), preview_chars)
    if isinstance(value, Mapping):
        return {
            k: redact_value(str(k), v, mode=mode, preview_chars=preview_chars)
            for k, v in value.items()
        }
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [redact_value(None, item, mode=mode, preview_chars=preview_chars) for item in value]
    return value if value is None or isinstance(value, (str, int, float)) else str(value)


def redact_mapping(
    payload: Mapping[str, Any], *, mode: str = "mask", preview_chars: int = 4
) -> dict[str, Any]:
    """Uses the Rust binding from 8 keys up (below that PyO3 marshalling costs more) unless a value is not JSON."""
    if _RUST and len(payload) >= 8:
        try:
            raw = json.dumps(dict(payload), ensure_ascii=False)
            return json.loads(
                dibaso_rust.redact_json(raw, sorted(SENSITIVE_KEYS), mode, preview_chars)
            )
        except TypeError, ValueError:
            pass
    return redact_value(None, payload, mode=mode, preview_chars=preview_chars)
