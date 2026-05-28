"""Canonical JSON + SHA-256 etag computation.

The single etag strategy for the generic UI runtime is:

    _etag = sha256(canonical_json(record)).hexdigest()

``canonical_json`` produces a deterministic byte representation:
sorted object keys, no insignificant whitespace, UTF-8 encoded. This
hash is robust against multi-table cascades because any change to any
field in the returned record changes the hash, regardless of which
underlying table's ``updated_at`` moved.

See ``_devel/010_execution_plan.yaml`` decision record DR03.
"""

from __future__ import annotations


import hashlib
import json
from typing import Any

try:
    import dibaso_rust  # type: ignore[import-not-found]
    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False

__all__ = ["canonical_json", "compute_etag"]


def canonical_json(value: Any) -> bytes:
    """Return a deterministic UTF-8 JSON byte string for ``value``."""
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    ).encode("utf-8")


def compute_etag(record: Any) -> str:
    """Return the SHA-256 hex digest of the canonical JSON of ``record``."""
    if _RUST:
        try:
            # Pre-serialise once in Python (default=str handles datetimes etc.)
            # then let Rust re-emit canonically and hash.
            raw = json.dumps(record, ensure_ascii=False, default=str)
            return dibaso_rust.etag_sha256(raw)
        except (TypeError, ValueError):
            pass
    return hashlib.sha256(canonical_json(record)).hexdigest()
