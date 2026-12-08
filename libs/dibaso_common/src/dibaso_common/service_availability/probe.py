"""Health and capability probe of one external service over HTTP."""

import logging
import time

import httpx

from ..observability import log_call
from .models import CapabilityProbeResult, ServiceDescriptor

log = logging.getLogger("dibaso.service_availability.probe")


@log_call("probe_service")
async def probe_service(
    descriptor: ServiceDescriptor, *, timeout: float = 5.0
) -> CapabilityProbeResult:
    """Healthy when the health URL answers 200 with ``status: ok``; any error yields an unhealthy result."""
    start = time.monotonic()
    healthy = False
    version = None
    capabilities: list[str] = []
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout)) as client:
            if descriptor.health_url:
                resp = await client.get(descriptor.health_url)
                if resp.status_code == 200:
                    data = resp.json()
                    healthy = data.get("status") == "ok"
                    version = data.get("version")
            if descriptor.capabilities_url and healthy:
                resp = await client.get(descriptor.capabilities_url)
                if resp.status_code == 200:
                    data = resp.json()
                    capabilities = data.get("capabilities", [])
                    version = version or data.get("version")
    except Exception as exc:
        log.warning(
            "service_probe_failed",
            extra={
                "event": "service_probe_failed",
                "payload": {"service_id": descriptor.service_id, "error": str(exc)},
            },
        )
        healthy, version, capabilities = False, None, []
    return CapabilityProbeResult(
        service_id=descriptor.service_id,
        healthy=healthy,
        version=version,
        capabilities=capabilities,
        latency_ms=round((time.monotonic() - start) * 1000, 1),
    )
