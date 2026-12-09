"""The one etag of the UI runtime: SHA-256 over canonical JSON (sorted keys, no whitespace, UTF-8) of the full record, via Rust when available."""

import hashlib
import json
from typing import Any

try:
    import dibaso_rust  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    dibaso_rust = None


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str
    ).encode("utf-8")


def compute_etag(record: Any) -> str:
    if dibaso_rust is not None:
        try:
            return dibaso_rust.etag_sha256(json.dumps(record, ensure_ascii=False, default=str))
        except TypeError, ValueError:
            pass
    return hashlib.sha256(canonical_json(record)).hexdigest()
