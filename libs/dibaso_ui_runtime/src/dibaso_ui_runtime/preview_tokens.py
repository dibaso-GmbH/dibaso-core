"""In-process TTL store for delete preview tokens.

A preview token binds a dry-run snapshot to a subsequent commit so the
user cannot commit against a stale cascade tree. Default TTL is 120s,
single-use.

DEV-ONLY backing: a process-local dict with monotonic-clock expiry.
Multi-worker / multi-replica deployments will see token misses;
``register_startup_warning`` is expected to emit a WARN in that case.
A Redis backend is tracked as a TODO (mirrors the captcha service).

See ``_devel/020_delete_cascade_plan.yaml`` decision record DR07.
"""

from __future__ import annotations


import secrets
import time
from dataclasses import dataclass
from typing import Any

__all__ = ["PreviewTokenStore", "PreviewSnapshot"]

_DEFAULT_TTL_SECONDS = 120.0


@dataclass(frozen=True)
class PreviewSnapshot:
    """Frozen snapshot of a delete preview returned to the client."""

    entity_key: str
    pk_values: tuple[str, ...]
    impact_signature: str   # stable hash of the cascade tree shape + counts
    expires_at: float       # monotonic clock seconds


class PreviewTokenStore:
    """Process-local TTL token store. Not safe across replicas."""

    def __init__(self, ttl_seconds: float = _DEFAULT_TTL_SECONDS) -> None:
        self._ttl = ttl_seconds
        self._items: dict[str, PreviewSnapshot] = {}

    def issue(
        self,
        *,
        entity_key: str,
        pk_values: list[str],
        impact_signature: str,
    ) -> tuple[str, float]:
        """Mint a new preview token. Returns (token, expires_at_monotonic)."""
        token = secrets.token_urlsafe(24)
        expires_at = time.monotonic() + self._ttl
        self._items[token] = PreviewSnapshot(
            entity_key=entity_key,
            pk_values=tuple(pk_values),
            impact_signature=impact_signature,
            expires_at=expires_at,
        )
        return token, expires_at

    def consume(self, token: str) -> PreviewSnapshot | None:
        """Return and remove the snapshot if it exists and is not expired."""
        snap = self._items.pop(token, None)
        if snap is None:
            return None
        if time.monotonic() > snap.expires_at:
            return None
        return snap

    def purge_expired(self) -> int:
        """Drop expired entries. Returns the number purged."""
        now = time.monotonic()
        stale = [t for t, s in self._items.items() if now > s.expires_at]
        for t in stale:
            self._items.pop(t, None)
        return len(stale)

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self._items)
