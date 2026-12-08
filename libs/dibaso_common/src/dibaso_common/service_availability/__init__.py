"""Registry of external services (health, capabilities, availability); a new service only needs a ServiceDescriptor."""

from .cache import ProbeCache
from .models import (
    CapabilityProbeResult,
    DegradationReason,
    ServiceAvailabilitySnapshot,
    ServiceDescriptor,
)
from .policy import build_degradation_response, is_feature_available, require_service
from .probe import probe_service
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
    "probe_service",
    "require_service",
]
