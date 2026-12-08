"""Provider contract behind AIRuntimeService: chat, optionally streaming chat."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from .models import AIChatRequest, AIChatResponse, AIStreamChunk


class AIProvider(ABC):
    @abstractmethod
    async def chat(self, request: AIChatRequest) -> AIChatResponse: ...

    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        raise NotImplementedError("stream_chat not implemented for this provider")
