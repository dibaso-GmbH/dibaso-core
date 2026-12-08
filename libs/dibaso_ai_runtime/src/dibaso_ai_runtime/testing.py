"""Test helper: an OpenAI-compatible provider served in-process by an ASGI app."""

from collections.abc import Callable

import httpx

from .openai_compatible import OpenAICompatibleProvider


def provider_from_asgi_app(
    *, app: Callable, api_key: str, model_name: str
) -> OpenAICompatibleProvider:
    return OpenAICompatibleProvider(
        base_url="http://testserver/v1",
        api_key=api_key,
        model_name=model_name,
        client=httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://testserver/v1"
        ),
    )
