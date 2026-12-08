"""Process-wide registry of external services and their cached availability."""

import datetime
import logging
import threading

from ..observability import log_call
from .cache import ProbeCache
from .models import (
    CapabilityProbeResult,
    DegradationReason,
    ServiceAvailabilitySnapshot,
    ServiceDescriptor,
)
from .probe import probe_service

log = logging.getLogger("dibaso.service_availability.registry")


class ServiceRegistry:
    _instance: ServiceRegistry | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._descriptors: dict[str, ServiceDescriptor] = {}
        self._cache = ProbeCache()
        self._enabled: dict[str, bool] = {}

    @classmethod
    def instance(cls) -> ServiceRegistry:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = None

    def register(self, descriptor: ServiceDescriptor, *, enabled: bool = True) -> None:
        self._descriptors[descriptor.service_id] = descriptor
        self._enabled[descriptor.service_id] = enabled
        log.info(
            "service_registered",
            extra={
                "event": "service_registered",
                "payload": {"service_id": descriptor.service_id, "enabled": enabled},
            },
        )

    def unregister(self, service_id: str) -> None:
        self._descriptors.pop(service_id, None)
        self._enabled.pop(service_id, None)
        self._cache.invalidate(service_id)

    def is_enabled(self, service_id: str) -> bool:
        return self._enabled.get(service_id, False)

    @log_call("probe")
    async def probe(self, service_id: str) -> CapabilityProbeResult:
        """Probe over the network unless a fresh cached result exists."""
        cached = self._cache.get_cached_result(service_id)
        if cached is not None:
            return cached
        descriptor = self._descriptors.get(service_id)
        if descriptor is None:
            return CapabilityProbeResult(service_id=service_id, healthy=False)
        result = await probe_service(descriptor)
        self._cache.cache_probe_result(result)
        return result

    @log_call("probe_all")
    async def probe_all(self) -> dict[str, CapabilityProbeResult]:
        return {
            service_id: await self.probe(service_id)
            if self._enabled.get(service_id, True)
            else CapabilityProbeResult(service_id=service_id, healthy=False)
            for service_id in self._descriptors
        }

    def get_snapshot(self, service_id: str) -> ServiceAvailabilitySnapshot:
        """Availability from the cache only; never probes."""
        now = datetime.datetime.now(datetime.UTC)
        if not self._enabled.get(service_id, False):
            return ServiceAvailabilitySnapshot(
                service_id=service_id,
                degradation_reasons=[DegradationReason.DISABLED_BY_CONFIG],
                checked_at=now,
            )
        cached = self._cache.get_cached_result(service_id)
        healthy = cached is not None and cached.healthy
        return ServiceAvailabilitySnapshot(
            service_id=service_id,
            available=healthy,
            capabilities=cached.capabilities if cached else [],
            degradation_reasons=[] if healthy else [DegradationReason.SERVICE_UNAVAILABLE],
            checked_at=now,
        )

    def is_available(self, service_id: str) -> bool:
        return self.get_snapshot(service_id).available

    @property
    def registered_services(self) -> list[str]:
        return list(self._descriptors)
