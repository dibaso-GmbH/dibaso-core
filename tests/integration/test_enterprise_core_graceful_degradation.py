"""Integration tests — graceful degradation when Enterprise Core is unavailable."""

from __future__ import annotations

import pytest
import httpx

from dibaso_common.service_availability import (
    ServiceDescriptor,
    ServiceRegistry,
    is_feature_available,
    build_degradation_response,
)
from dibaso_enterprise_core_contracts import CapabilityName


@pytest.fixture(autouse=True)
def reset_registry():
    """Reset the ServiceRegistry singleton between tests."""
    ServiceRegistry.reset()
    yield
    ServiceRegistry.reset()


class TestGracefulDegradation:
    def test_service_unavailable_returns_degradation(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(
            service_id="enterprise_core",
            health_url="http://unreachable:9999/health",
        )
        registry.register(descriptor, enabled=True)
        # Without a cached probe, the service should be considered unavailable
        assert registry.is_available("enterprise_core") is False
        snapshot = registry.get_snapshot("enterprise_core")
        assert snapshot.available is False
        assert "service_unavailable" in [r.value for r in snapshot.degradation_reasons]

    def test_disabled_service_feature_check(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(service_id="enterprise_core")
        registry.register(descriptor, enabled=False)
        assert is_feature_available("enterprise_core") is False
        assert is_feature_available("enterprise_core", "search") is False

    def test_degradation_response_structure(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(service_id="enterprise_core")
        registry.register(descriptor, enabled=False)
        response = build_degradation_response("enterprise_core")
        assert response["service_id"] == "enterprise_core"
        assert response["available"] is False
        assert "degradation_reasons" in response
        assert "checked_at" in response

    @pytest.mark.asyncio
    async def test_probe_all_with_mixed_availability(self):
        registry = ServiceRegistry.instance()
        # Register two services: one enabled (but unreachable), one disabled
        registry.register(
            ServiceDescriptor(
                service_id="enterprise_core",
                health_url="http://unreachable:9999/health",
            ),
            enabled=True,
        )
        registry.register(
            ServiceDescriptor(service_id="other_service"),
            enabled=False,
        )
        results = await registry.probe_all()
        assert "enterprise_core" in results
        assert "other_service" in results
        assert results["other_service"].healthy is False
