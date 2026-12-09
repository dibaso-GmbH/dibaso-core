"""Gated /v1/ai/demo routes: chat and NDJSON stream through AIRuntimeService, optionally against the testkit vLLM mock."""

import json
import os
from collections.abc import AsyncIterator

from dibaso_ai_runtime import (
    AIChatMessage,
    AIChatRequest,
    AIRuntimeService,
    build_default_runtime_service,
)
from dibaso_ai_runtime.config import load_ai_runtime_config
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from dibaso_common.settings import get_bool
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


def _demo_enabled() -> None:
    if not get_bool("DIBASO_ENABLE_DEMO_ENDPOINTS"):
        raise AppError("NOT_FOUND")


router = APIRouter(
    prefix="/v1/ai/demo",
    dependencies=[Depends(_demo_enabled), Depends(get_security_context)],
    tags=["ai-demo"],
    responses={200: {"description": "Demo response — not for production use"}},
)


class AIDemoRequest(BaseModel):
    message: str
    provider_alias: str = "openai_compat"
    model_alias: str = "mock-model"
    deadline_ms: int = Field(default=1500, ge=1)
    mock_mode: str | None = None


def build_demo_service(mock_mode: str | None) -> AIRuntimeService:
    if os.getenv("DIBASO_AI_DEMO_MOCK", "0").strip() in {"1", "true", "True"}:
        try:
            from dibaso_ai_runtime.testing import provider_from_asgi_app
            from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app
        except ModuleNotFoundError as exc:
            raise AppError(
                "AI_DEMO_TESTKIT_MISSING",
                meta={"missing_module": exc.name or "dibaso_testkit"},
            ) from exc

        def _factory(request: AIChatRequest):
            app = create_vllm_openai_mock_app(
                required_api_key=os.getenv("DIBASO_AI_API_KEY", "test-key"),
                mode=mock_mode or os.getenv("DIBASO_AI_DEMO_MOCK_MODE", "ok"),
            )
            return provider_from_asgi_app(
                app=app,
                api_key=os.getenv("DIBASO_AI_API_KEY", "test-key"),
                model_name=request.model_alias,
            )

        return AIRuntimeService(service_name="agent-api", provider_factory=_factory)

    cfg = load_ai_runtime_config()
    return build_default_runtime_service(service_name="agent-api", config=cfg)


@router.post("/chat")
@log_call("ai_demo_chat")
async def ai_demo_chat(body: AIDemoRequest) -> dict:
    service = build_demo_service(body.mock_mode)
    result = await service.chat(
        AIChatRequest(
            provider_alias=body.provider_alias,
            model_alias=body.model_alias,
            messages=[AIChatMessage(role="user", content=body.message)],
            deadline_ms=body.deadline_ms,
        )
    )
    return result.model_dump()


@router.post("/stream")
@log_call("ai_demo_stream")
async def ai_demo_stream(body: AIDemoRequest):
    service = build_demo_service(body.mock_mode)

    async def _gen() -> AsyncIterator[bytes]:
        try:
            async for chunk in service.stream_chat(
                AIChatRequest(
                    provider_alias=body.provider_alias,
                    model_alias=body.model_alias,
                    operation="chat.stream",
                    messages=[AIChatMessage(role="user", content=body.message)],
                    deadline_ms=body.deadline_ms,
                )
            ):
                yield (chunk.model_dump_json() + "\n").encode("utf-8")
        except Exception as exc:
            code = getattr(exc, "code", "AI_STREAM_ABORTED")
            yield (json.dumps({"error": {"code": code, "message": str(exc)}}) + "\n").encode(
                "utf-8"
            )

    return StreamingResponse(_gen(), media_type="application/x-ndjson")
