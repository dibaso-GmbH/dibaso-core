"""Generic service probing."""

from __future__ import annotations

import logging
import time

import httpx

from dibaso_common.observability import log_call

from .models import CapabilityProbeResult, ServiceDescriptor

log = logging.getLogger("dibaso.service_availability.probe")


@log_call("probe_service")
async def probe_service(
    descriptor: ServiceDescriptor,
    *,
    timeout: float = 5.0,
) -> CapabilityProbeResult:
    """Probe a single service for health and capabilities."""
    start = time.monotonic()
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(timeout)) as client:
            healthy = False
            version = None
            capabilities: list[str] = []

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
                    if not version:
                        version = data.get("version")

            latency_ms = (time.monotonic() - start) * 1000
            return CapabilityProbeResult(
                service_id=descriptor.service_id,
                healthy=healthy,
                version=version,
                capabilities=capabilities,
                latency_ms=round(latency_ms, 1),
            )

    except Exception as exc:
        latency_ms = (time.monotonic() - start) * 1000
        log.warning(
            "service_probe_failed",
            extra={
                "event": "service_probe_failed",
                "payload": {"service_id": descriptor.service_id, "error": str(exc)},
            },
        )
        return CapabilityProbeResult(
            service_id=descriptor.service_id,
            healthy=False,
            capabilities=[],
            latency_ms=round(latency_ms, 1),
        )


@log_call("probe_all_services")
async def probe_all_services(
    descriptors: list[ServiceDescriptor],
    *,
    timeout: float = 5.0,
) -> dict[str, CapabilityProbeResult]:
    """Probe multiple services and return results keyed by service_id."""
    import asyncio

    results = await asyncio.gather(
        *(probe_service(d, timeout=timeout) for d in descriptors),
        return_exceptions=True,
    )
    out: dict[str, CapabilityProbeResult] = {}
    for descriptor, result in zip(descriptors, results, strict=True):
        if isinstance(result, CapabilityProbeResult):
            out[descriptor.service_id] = result
        else:
            out[descriptor.service_id] = CapabilityProbeResult(
                service_id=descriptor.service_id, healthy=False, capabilities=[]
            )
    return out
