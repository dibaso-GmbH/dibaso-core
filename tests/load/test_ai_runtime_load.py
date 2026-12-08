"""Bounded load on the agent_api AI demo endpoints with the offline mock; thresholds: docs/testing/phase1_load_thresholds.md."""

import asyncio
import time

import pytest

CONCURRENT_REQUESTS = 20


async def _burst(client, mode: str, monkeypatch) -> tuple[list[int], list[float]]:
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", mode)

    async def one(i: int) -> tuple[int, float]:
        start = time.perf_counter()
        resp = await client.post("/v1/ai/demo/chat", json={"message": f"load {i}"}, timeout=15.0)
        return resp.status_code, time.perf_counter() - start

    results = await asyncio.gather(*(one(i) for i in range(CONCURRENT_REQUESTS)))
    return [s for s, _ in results], sorted(t for _, t in results)


@pytest.mark.asyncio
async def test_bounded_load_ai_chat_happy_path(ai_demo, monkeypatch):
    statuses, latencies = await _burst(ai_demo, "ok", monkeypatch)
    assert statuses == [200] * CONCURRENT_REQUESTS
    assert latencies[int(CONCURRENT_REQUESTS * 0.95)] < 5.0


@pytest.mark.asyncio
async def test_bounded_load_ai_chat_failure_mode(ai_demo, monkeypatch):
    start = time.perf_counter()
    statuses, _ = await _burst(ai_demo, "rate_limit_429", monkeypatch)
    assert time.perf_counter() - start < 30.0
    assert statuses == [429] * CONCURRENT_REQUESTS


@pytest.mark.asyncio
async def test_metrics_present_after_load(ai_demo, monkeypatch):
    await _burst(ai_demo, "ok", monkeypatch)
    metrics = await ai_demo.get("/metrics")
    assert metrics.status_code == 200
    assert "dibaso_ai_requests_total" in metrics.text
    assert "dibaso_http_requests_total" in metrics.text
