"""Integration tests — capability probe and ServiceRegistry."""

from __future__ import annotations

import httpx
import pytest
from dibaso_common.service_availability import ServiceDescriptor, ServiceRegistry
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_enterprise_core_contracts import CapabilityName
from enterprise_core_mock.main import app as mock_app


@pytest.fixture(autouse=True)
def reset_registry():
    """Reset the ServiceRegistry singleton between tests."""
    ServiceRegistry.reset()
    yield
    ServiceRegistry.reset()


@pytest.fixture
def ec_client():
    config = EnterpriseCoreConfig(base_url="http://testserver", enabled=True)
    client = EnterpriseCoreClient(config)
    client._http = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=mock_app),
        base_url="http://testserver",
        timeout=httpx.Timeout(5.0),
    )
    return client


class TestCapabilityProbe:
    @pytest.mark.asyncio
    async def test_probe_returns_healthy(self, ec_client):
        result = await ec_client.probe()
        assert result.healthy is True
        assert result.service_id == "enterprise_core"
        assert CapabilityName.SEARCH in result.capabilities

    @pytest.mark.asyncio
    async def test_probe_measures_latency(self, ec_client):
        result = await ec_client.probe()
        assert result.latency_ms is not None
        assert result.latency_ms >= 0


class TestServiceRegistry:
    def test_register_and_check_enabled(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(
            service_id="enterprise_core",
            health_url="http://testserver/health",
            capabilities_url="http://testserver/v1/capabilities",
        )
        registry.register(descriptor, enabled=True)
        assert registry.is_enabled("enterprise_core") is True
        assert "enterprise_core" in registry.registered_services

    def test_disabled_service(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(service_id="enterprise_core")
        registry.register(descriptor, enabled=False)
        assert registry.is_enabled("enterprise_core") is False
        assert registry.is_available("enterprise_core") is False

    def test_unregistered_service(self):
        registry = ServiceRegistry.instance()
        assert registry.is_enabled("nonexistent") is False
        assert registry.is_available("nonexistent") is False

    def test_snapshot_of_disabled_service(self):
        registry = ServiceRegistry.instance()
        descriptor = ServiceDescriptor(service_id="enterprise_core")
        registry.register(descriptor, enabled=False)
        snapshot = registry.get_snapshot("enterprise_core")
        assert snapshot.available is False
        assert "disabled_by_config" in [r.value for r in snapshot.degradation_reasons]
