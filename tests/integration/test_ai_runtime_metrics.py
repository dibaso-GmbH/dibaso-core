"""An AI demo call shows up in agent_api's Prometheus metrics with provider and model labels."""

import pytest


@pytest.mark.asyncio
async def test_ai_metrics_surface(ai_demo):
    await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    r = await ai_demo.get("/metrics")
    assert r.status_code == 200
    for fragment in (
        "dibaso_ai_requests_total",
        "dibaso_http_requests_total",
        "dibaso_http_request_duration_seconds",
        "provider_alias=",
        "model_alias=",
    ):
        assert fragment in r.text
