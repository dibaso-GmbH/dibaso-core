"""Service availability abstraction for dibaso-core.

Provides a generic registry pattern for tracking external service health,
capabilities, and availability. Adding a new external service requires only
registering a ``ServiceDescriptor``.

Usage::

    from dibaso_common.service_availability import ServiceRegistry, ServiceDescriptor

    registry = ServiceRegistry.instance()
    registry.register(ServiceDescriptor(
        service_id="enterprise_core",
        health_url="http://enterprise-core-mock:8055/health",
        capabilities_url="http://enterprise-core-mock:8055/v1/capabilities",
    ))

    # Probe
    result = await registry.probe("enterprise_core")

    # Check availability (from cache, no network call)
    if registry.is_available("enterprise_core"):
        ...
"""

from .cache import ProbeCache
from .models import (
    CapabilityProbeResult,
    DegradationReason,
    ServiceAvailabilitySnapshot,
    ServiceDescriptor,
)
from .policy import build_degradation_response, is_feature_available, require_service
from .probe import probe_all_services, probe_service
from .registry import ServiceRegistry

__all__ = [
    "CapabilityProbeResult",
    "DegradationReason",
    "ProbeCache",
    "ServiceAvailabilitySnapshot",
    "ServiceDescriptor",
    "ServiceRegistry",
    "build_degradation_response",
    "is_feature_available",
    "probe_all_services",
    "probe_service",
    "require_service",
]
