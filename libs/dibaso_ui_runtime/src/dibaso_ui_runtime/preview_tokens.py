"""In-process, single-use delete preview tokens with a TTL, binding a commit to the cascade the user previewed; not shared across workers."""

import secrets
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class PreviewSnapshot:
    entity_key: str
    pk_values: tuple[str, ...]
    impact_signature: str
    expires_at: float


class PreviewTokenStore:
    def __init__(self, ttl_seconds: float = 120.0) -> None:
        self._ttl = ttl_seconds
        self._items: dict[str, PreviewSnapshot] = {}

    def issue(
        self, *, entity_key: str, pk_values: list[str], impact_signature: str
    ) -> tuple[str, float]:
        """Return the token and its expiry on the monotonic clock."""
        now = time.monotonic()
        self._items = {t: s for t, s in self._items.items() if now <= s.expires_at}
        token = secrets.token_urlsafe(24)
        expires_at = now + self._ttl
        self._items[token] = PreviewSnapshot(
            entity_key, tuple(pk_values), impact_signature, expires_at
        )
        return token, expires_at

    def consume(self, token: str) -> PreviewSnapshot | None:
        snap = self._items.pop(token, None)
        return snap if snap is not None and time.monotonic() <= snap.expires_at else None
