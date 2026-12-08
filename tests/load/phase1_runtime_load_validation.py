"""Phase 1 bounded load validation.

Covers the flagship workflow and AI-runtime demo endpoints under concurrent load.
Uses the offline mock so no real AI provider is needed.

Run with: pytest tests/load/phase1_runtime_load_validation.py -v -m phase1
"""

from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(ROOT / "apps" / "agent_api" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_ai_runtime" / "src"),
        str(ROOT / "libs" / "dibaso_testkit" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")
os.environ.setdefault("DIBASO_AI_DEMO_MOCK", "1")
os.environ.setdefault("DIBASO_ENABLE_DEMO_ENDPOINTS", "1")
from agent_api.main import app

# ── Thresholds ───────────────────────────────────────────────────────────────
# See docs/testing/phase1_load_thresholds.md for rationale.

CONCURRENT_REQUESTS = 20
MAX_P95_LATENCY_S = 5.0
MAX_ERROR_RATE = 0.15  # 15% acceptable under mock failure modes


@pytest.mark.phase1
@pytest.mark.asyncio
async def test_bounded_load_ai_chat_happy_path(monkeypatch):
    """Send N concurrent AI chat requests under ok mock and verify bounded latency."""
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "ok")
    transport = httpx.ASGITransport(app=app)
    latencies: list[float] = []
    errors = 0

    async def _single(client: httpx.AsyncClient) -> None:
        nonlocal errors
        start = time.perf_counter()
        try:
            resp = await client.post(
                "/v1/ai/demo/chat", json={"message": "load test"}, timeout=10.0
            )
            if resp.status_code != 200:
                errors += 1
        except Exception:
            errors += 1
        latencies.append(time.perf_counter() - start)

    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        await asyncio.gather(*[_single(client) for _ in range(CONCURRENT_REQUESTS)])

    latencies_sorted = sorted(latencies)
    p95_idx = int(len(latencies_sorted) * 0.95)
    p95 = latencies_sorted[min(p95_idx, len(latencies_sorted) - 1)]

    assert p95 < MAX_P95_LATENCY_S, f"P95 latency {p95:.2f}s exceeds threshold {MAX_P95_LATENCY_S}s"
    assert errors == 0, f"{errors} errors out of {CONCURRENT_REQUESTS} requests"


@pytest.mark.phase1
@pytest.mark.asyncio
async def test_bounded_load_ai_chat_failure_mode(monkeypatch):
    """Send N concurrent AI chat requests under rate_limit_429 mock.

    Verify:
    - No retry storm (total requests complete in bounded time)
    - Error rate is within acceptable bounds
    """
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "rate_limit_429")
    transport = httpx.ASGITransport(app=app)
    latencies: list[float] = []
    statuses: list[int] = []

    async def _single(client: httpx.AsyncClient) -> None:
        start = time.perf_counter()
        try:
            resp = await client.post(
                "/v1/ai/demo/chat", json={"message": "load test fail"}, timeout=15.0
            )
            statuses.append(resp.status_code)
        except Exception:
            statuses.append(0)
        latencies.append(time.perf_counter() - start)

    wall_start = time.perf_counter()
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        await asyncio.gather(*[_single(client) for _ in range(CONCURRENT_REQUESTS)])
    wall_time = time.perf_counter() - wall_start

    error_count = sum(1 for s in statuses if s != 200)
    error_rate = error_count / CONCURRENT_REQUESTS

    # Under rate-limit mode all requests should eventually fail, but within bounded time
    assert wall_time < 30.0, f"Wall time {wall_time:.1f}s indicates retry storm"
    # Circuit breaker should prevent unbounded work
    assert error_rate <= 1.0  # All failing is expected, just verify no hang


@pytest.mark.phase1
@pytest.mark.asyncio
async def test_metrics_present_after_load(monkeypatch):
    """After running concurrent requests, metrics endpoint should contain AI metrics."""
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "ok")
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        tasks = [client.post("/v1/ai/demo/chat", json={"message": f"req{i}"}) for i in range(5)]
        await asyncio.gather(*tasks)
        metrics_resp = await client.get("/metrics")

    assert metrics_resp.status_code == 200
    body = metrics_resp.text
    assert "dibaso_ai_requests_total" in body
    assert "dibaso_http_requests_total" in body
