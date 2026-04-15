from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Literal

AiOperation = Literal['chat.completions', 'chat.stream', 'embeddings']


class AIChatMessage(BaseModel):
    role: str
    content: str


class DeadlineBudget(BaseModel):
    total_ms: int = Field(default=1500, ge=1)


class RetryPolicy(BaseModel):
    max_attempts: int = Field(default=2, ge=1)
    base_delay_seconds: float = Field(default=0.1, ge=0)
    max_delay_seconds: float = Field(default=1.0, ge=0)
    jitter: bool = True


class CircuitPolicy(BaseModel):
    failure_threshold: int = Field(default=3, ge=1)
    open_seconds: float = Field(default=30.0, ge=0)
    half_open_max_trials: int = Field(default=1, ge=1)


class ConcurrencyPolicy(BaseModel):
    limit: int = Field(default=8, ge=1)
    mode: Literal['queue', 'reject'] = 'queue'


class FallbackTarget(BaseModel):
    provider_alias: str
    model_alias: str


class FallbackChain(BaseModel):
    targets: list[FallbackTarget] = Field(default_factory=list)


class AIChatRequest(BaseModel):
    provider_alias: str
    model_alias: str
    operation: AiOperation = 'chat.completions'
    messages: list[AIChatMessage]
    max_tokens: int | None = None
    temperature: float | None = None
    deadline_ms: int = Field(default=1500, ge=1)


class AIUsage(BaseModel):
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class AIChatResponse(BaseModel):
    provider_alias: str
    model_alias: str
    operation: AiOperation = 'chat.completions'
    content: str
    usage: AIUsage = Field(default_factory=AIUsage)
    raw_response_hash: str | None = None
    upstream_request_id: str | None = None


class AIStreamChunk(BaseModel):
    content: str = ''
    done: bool = False
    first_token: bool = False
