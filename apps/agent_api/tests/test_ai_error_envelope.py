"""AI runtime errors answer with their HTTP status and the catalog message in the request locale."""

import httpx
import pytest
from agent_api.main import app
from dibaso_common.error_messages import resolve_message


@pytest.mark.parametrize(
    ("mode", "code", "status"),
    [("rate_limit_429", "AI_RATE_LIMITED", 429), ("upstream_5xx", "AI_UPSTREAM_5XX", 502)],
)
async def test_ai_error_envelope(monkeypatch, mode, code, status) -> None:
    monkeypatch.setenv("DIBASO_ENABLE_DEMO_ENDPOINTS", "1")
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        response = await client.post(
            "/v1/ai/demo/chat",
            json={"message": "hi", "mock_mode": mode},
            headers={"Accept-Language": "de-DE"},
        )
    assert response.status_code == status
    error = response.json()["error"]
    assert (error["code"], error["message"]) == (code, resolve_message(code, locale="de-DE"))
