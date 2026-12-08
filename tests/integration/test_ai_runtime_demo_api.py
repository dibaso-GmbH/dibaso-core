from __future__ import annotations

import os
import sys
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


@pytest.mark.asyncio
async def test_ai_runtime_demo_chat_uses_openai_compatible_mock() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["content"] == "mock:hello"
    assert body["provider_alias"] == "openai_compat"
