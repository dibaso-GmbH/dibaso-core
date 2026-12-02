from __future__ import annotations

import httpx
from fastapi import FastAPI

from .openai_compatible import OpenAICompatibleProvider


def provider_from_asgi_app(
    *, app: FastAPI, api_key: str = "test-key", model_name: str = "mock-model"
) -> OpenAICompatibleProvider:
    client = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver/v1"
    )
    return OpenAICompatibleProvider(
        base_url="http://testserver/v1", api_key=api_key, model_name=model_name, client=client
    )
