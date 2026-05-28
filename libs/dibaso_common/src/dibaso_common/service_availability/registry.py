"""Service registry — singleton for service availability tracking."""

from __future__ import annotations

from dibaso_common.observability import log_call

import asyncio
import datetime
import logging
import threading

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
    """Thread-safe registry for external service descriptors and availability."""

    _instance: ServiceRegistry | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._descriptors: dict[str, ServiceDescriptor] = {}
        self._cache = ProbeCache()
        self._enabled: dict[str, bool] = {}

    @classmethod
    def instance(cls) -> ServiceRegistry:
        """Return the singleton registry instance."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Reset the singleton (for testing)."""
        with cls._lock:
            cls._instance = None

    def register(self, descriptor: ServiceDescriptor, *, enabled: bool = True) -> None:
        """Register a service descriptor."""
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
        """Remove a service from the registry."""
        self._descriptors.pop(service_id, None)
        self._enabled.pop(service_id, None)
        self._cache.invalidate(service_id)

    def is_enabled(self, service_id: str) -> bool:
        """Check if a service is enabled by configuration."""
        return self._enabled.get(service_id, False)

    @log_call("probe")
    async def probe(self, service_id: str) -> CapabilityProbeResult:
        """Probe a specific service (uses cache if available)."""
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
        """Probe all registered services."""
        results: dict[str, CapabilityProbeResult] = {}
        for service_id, descriptor in self._descriptors.items():
            if not self._enabled.get(service_id, True):
                results[service_id] = CapabilityProbeResult(
                    service_id=service_id, healthy=False, capabilities=[]
                )
                continue
            results[service_id] = await self.probe(service_id)
        return results

    def get_snapshot(self, service_id: str) -> ServiceAvailabilitySnapshot:
        """Get current availability snapshot (from cache, no network call)."""
        if not self._enabled.get(service_id, False):
            return ServiceAvailabilitySnapshot(
                service_id=service_id,
                available=False,
                degradation_reasons=[DegradationReason.DISABLED_BY_CONFIG],
                checked_at=datetime.datetime.now(datetime.UTC),
            )

        cached = self._cache.get_cached_result(service_id)
        if cached is None:
            return ServiceAvailabilitySnapshot(
                service_id=service_id,
                available=False,
                degradation_reasons=[DegradationReason.SERVICE_UNAVAILABLE],
                checked_at=datetime.datetime.now(datetime.UTC),
            )

        reasons: list[DegradationReason] = []
        if not cached.healthy:
            reasons.append(DegradationReason.SERVICE_UNAVAILABLE)

        return ServiceAvailabilitySnapshot(
            service_id=service_id,
            available=cached.healthy and not reasons,
            capabilities=cached.capabilities,
            degradation_reasons=reasons,
            checked_at=datetime.datetime.now(datetime.UTC),
        )

    def is_available(self, service_id: str) -> bool:
        """Quick check if a service is available (from cache)."""
        snapshot = self.get_snapshot(service_id)
        return snapshot.available

    @property
    def registered_services(self) -> list[str]:
        """List all registered service IDs."""
        return list(self._descriptors.keys())
