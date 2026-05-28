"""TTL-based cache for service probe results."""

from __future__ import annotations


import datetime
import threading

from .models import CapabilityProbeResult


class ProbeCache:
    """Thread-safe TTL cache for service probe results."""

    def __init__(self, default_ttl_seconds: float = 60.0) -> None:
        self._default_ttl = default_ttl_seconds
        self._lock = threading.Lock()
        self._entries: dict[str, tuple[CapabilityProbeResult, datetime.datetime]] = {}
        self._ttls: dict[str, float] = {}

    def set_ttl(self, service_id: str, ttl_seconds: float) -> None:
        """Configure a per-service TTL."""
        with self._lock:
            self._ttls[service_id] = ttl_seconds

    def cache_probe_result(self, result: CapabilityProbeResult) -> None:
        """Store a probe result."""
        with self._lock:
            self._entries[result.service_id] = (
                result,
                datetime.datetime.now(datetime.UTC),
            )

    def get_cached_result(self, service_id: str) -> CapabilityProbeResult | None:
        """Return cached result if still within TTL, else None."""
        with self._lock:
            entry = self._entries.get(service_id)
            if entry is None:
                return None
            result, cached_at = entry
            ttl = self._ttls.get(service_id, self._default_ttl)
            age = (datetime.datetime.now(datetime.UTC) - cached_at).total_seconds()
            if age > ttl:
                del self._entries[service_id]
                return None
            return result

    def invalidate(self, service_id: str) -> None:
        """Remove cached result for a service."""
        with self._lock:
            self._entries.pop(service_id, None)

    def invalidate_all(self) -> None:
        """Clear all cached results."""
        with self._lock:
            self._entries.clear()
