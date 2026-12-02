from __future__ import annotations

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
from dibaso_common.observability import log_call
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/ai/demo",
    tags=["ai-demo"],
    responses={200: {"description": "Demo response — not for production use"}},
)


class AIDemoRequest(BaseModel):
    message: str
    provider_alias: str = "openai_compat"
    model_alias: str = "mock-model"
    deadline_ms: int = Field(default=1500, ge=1)
    mock_mode: str | None = None


def build_demo_service() -> AIRuntimeService:
    if os.getenv("DIBASO_AI_DEMO_MOCK", "0").strip() in {"1", "true", "True"}:
        try:
            from dibaso_ai_runtime.testing import provider_from_asgi_app
            from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app
        except ModuleNotFoundError as exc:
            from dibaso_common.errors import AppError

            raise AppError(
                "AI_DEMO_TESTKIT_MISSING",
                meta={"missing_module": exc.name or "dibaso_testkit"},
            ) from exc

        def _factory(request: AIChatRequest):
            app = create_vllm_openai_mock_app(
                required_api_key=os.getenv("DIBASO_AI_API_KEY", "test-key"),
                mode=os.getenv("DIBASO_AI_DEMO_MOCK_MODE", "ok"),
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
    if body.mock_mode:
        os.environ["DIBASO_AI_DEMO_MOCK_MODE"] = body.mock_mode
    service = build_demo_service()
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
    if body.mock_mode:
        os.environ["DIBASO_AI_DEMO_MOCK_MODE"] = body.mock_mode
    service = build_demo_service()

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
