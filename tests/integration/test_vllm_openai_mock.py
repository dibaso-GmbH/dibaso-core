from __future__ import annotations

import httpx
import pytest

pytest.importorskip("openai")
from openai import AsyncOpenAI

from dibaso_testkit import create_vllm_openai_mock_app


@pytest.mark.integration
@pytest.mark.asyncio
async def test_openai_sdk_can_talk_to_vllm_mock():
    app = create_vllm_openai_mock_app(required_api_key="test-key")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as http_client:
        client = AsyncOpenAI(
            api_key="test-key",
            base_url="http://testserver/v1",
            http_client=http_client,
        )

        chat = await client.chat.completions.create(
            model="mock-model",
            messages=[{"role": "user", "content": "hello framework"}],
        )
        assert chat.choices[0].message.content == "mock:hello framework"

        emb = await client.embeddings.create(
            model="mock-embedding-model",
            input="inventory item 23455",
        )
        assert len(emb.data) == 1
        assert len(emb.data[0].embedding) == 8
