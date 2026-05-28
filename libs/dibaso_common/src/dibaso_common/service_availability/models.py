"""Service availability models."""

from __future__ import annotations


import datetime
from collections.abc import Awaitable, Callable
from enum import StrEnum

from pydantic import BaseModel, Field


class DegradationReason(StrEnum):
    """Reasons why a service may be degraded."""

    SERVICE_UNAVAILABLE = "service_unavailable"
    CAPABILITY_DENIED = "capability_denied"
    TIMEOUT = "timeout"
    AUTH_FAILURE = "auth_failure"
    DISABLED_BY_CONFIG = "disabled_by_config"


class ServiceDescriptor(BaseModel):
    """Descriptor for a registered external service."""

    service_id: str
    health_url: str | None = None
    capabilities_url: str | None = None

    model_config = {"arbitrary_types_allowed": True}


class CapabilityProbeResult(BaseModel):
    """Result of probing a service's capabilities."""

    service_id: str
    healthy: bool = False
    version: str | None = None
    capabilities: list[str] = Field(default_factory=list)
    latency_ms: float | None = None


class ServiceAvailabilitySnapshot(BaseModel):
    """Point-in-time snapshot of a service's availability."""

    service_id: str
    available: bool = False
    capabilities: list[str] = Field(default_factory=list)
    checked_at: datetime.datetime | None = None
    degradation_reasons: list[DegradationReason] = Field(default_factory=list)
