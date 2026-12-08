"""Thread-safe TTL cache of service probe results."""

import datetime
import threading

from .models import CapabilityProbeResult


class ProbeCache:
    def __init__(self, ttl_seconds: float = 60.0) -> None:
        self._ttl = ttl_seconds
        self._lock = threading.Lock()
        self._entries: dict[str, tuple[CapabilityProbeResult, datetime.datetime]] = {}

    def cache_probe_result(self, result: CapabilityProbeResult) -> None:
        with self._lock:
            self._entries[result.service_id] = (result, datetime.datetime.now(datetime.UTC))

    def get_cached_result(self, service_id: str) -> CapabilityProbeResult | None:
        """The cached result, or None when absent or older than the TTL (then it is evicted)."""
        with self._lock:
            entry = self._entries.get(service_id)
            if entry is None:
                return None
            result, cached_at = entry
            if (datetime.datetime.now(datetime.UTC) - cached_at).total_seconds() > self._ttl:
                del self._entries[service_id]
                return None
            return result

    def invalidate(self, service_id: str) -> None:
        with self._lock:
            self._entries.pop(service_id, None)
