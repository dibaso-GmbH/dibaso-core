"""agent_api echoes x-request-id and returns a traceparent on an AI demo call."""

import pytest


@pytest.mark.asyncio
async def test_request_id_and_traceparent_echo(ai_demo):
    r = await ai_demo.post(
        "/v1/ai/demo/chat",
        json={"message": "hello"},
        headers={
            "x-request-id": "abc12345",
            "traceparent": "00-0123456789abcdef0123456789abcdef-0123456789abcdef-01",
        },
    )
    assert r.status_code == 200
    assert r.headers.get("x-request-id") == "abc12345"
    assert r.headers.get("traceparent")
