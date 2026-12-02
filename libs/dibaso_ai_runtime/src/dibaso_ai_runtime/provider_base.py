from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from dibaso_common.observability import log_call

from .models import AIChatRequest, AIChatResponse, AIStreamChunk


class AIProvider(ABC):
    @abstractmethod
    async def chat(self, request: AIChatRequest) -> AIChatResponse: ...

    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        raise NotImplementedError("stream_chat not implemented for this provider")

    @log_call("embeddings")
    async def embeddings(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("embeddings not implemented for this provider")
