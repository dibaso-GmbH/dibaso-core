"""Service availability models."""

import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class DegradationReason(StrEnum):
    SERVICE_UNAVAILABLE = "service_unavailable"
    CAPABILITY_DENIED = "capability_denied"
    TIMEOUT = "timeout"
    AUTH_FAILURE = "auth_failure"
    DISABLED_BY_CONFIG = "disabled_by_config"


class ServiceDescriptor(BaseModel):
    service_id: str
    health_url: str | None = None
    capabilities_url: str | None = None


class CapabilityProbeResult(BaseModel):
    service_id: str
    healthy: bool = False
    version: str | None = None
    capabilities: list[str] = Field(default_factory=list)
    latency_ms: float | None = None


class ServiceAvailabilitySnapshot(BaseModel):
    service_id: str
    available: bool = False
    capabilities: list[str] = Field(default_factory=list)
    checked_at: datetime.datetime | None = None
    degradation_reasons: list[DegradationReason] = Field(default_factory=list)
