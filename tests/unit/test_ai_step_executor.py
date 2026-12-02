"""Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.

These tests do not touch the network. They wire AIStepExecutor against
``dibaso_testkit.vllm_openai_mock`` via ``provider_from_asgi_app``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# dibaso_testkit lives in the workspace but isn't always on sys.path
# during unit-only runs. Ensure it is importable.
_TESTKIT_SRC = Path(__file__).resolve().parents[2] / "libs" / "dibaso_testkit" / "src"
if str(_TESTKIT_SRC) not in sys.path:
    sys.path.insert(0, str(_TESTKIT_SRC))

from dibaso_ai_runtime import AIRuntimeService
from dibaso_ai_runtime.testing import provider_from_asgi_app
from dibaso_common.errors import AppError
from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app
from dibaso_workflows.executors.ai_step import AIStepExecutor


def _service(mode: str = "ok") -> AIRuntimeService:
    def _factory(_request):
        app = create_vllm_openai_mock_app(required_api_key="test-key", mode=mode)
        return provider_from_asgi_app(app=app, api_key="test-key", model_name="mock-model")

    return AIRuntimeService(service_name="test-ai-step", provider_factory=_factory)


@pytest.mark.asyncio
async def test_ai_step_unstructured_returns_text() -> None:
    executor = AIStepExecutor(service=_service())
    result = await executor.execute(
        task={
            "node_key": "n1",
            "input_json": {
                "user": "ping",
                "provider_alias": "mock",
                "model_alias": "mock-model",
            },
            "ai_budget": {"max_tokens": 16, "deadline_ms": 5000, "temperature": 0.0},
        },
        run={},
        context={},
        pool=None,
        ctx=None,
    )
    assert result.output_json is not None
    assert "text" in result.output_json
    assert result.output_json["structured"] is None
    assert result.output_json["attempts"] == 1
    assert result.output_json["model_used"] == "mock-model"


@pytest.mark.asyncio
async def test_ai_step_missing_user_raises() -> None:
    executor = AIStepExecutor(service=_service())
    with pytest.raises(AppError, match="WF_AI_MISSING_PROMPT"):
        await executor.execute(
            task={"node_key": "n1", "input_json": {}},
            run={},
            context={},
            pool=None,
            ctx=None,
        )


@pytest.mark.asyncio
async def test_ai_step_provider_failure_maps_to_apperror() -> None:
    """Mock in 'upstream_5xx' mode returns 5xx — must surface as WF_AI_PROVIDER_FAILED."""
    executor = AIStepExecutor(service=_service(mode="upstream_5xx"))
    with pytest.raises(AppError, match="WF_AI_PROVIDER_FAILED"):
        await executor.execute(
            task={
                "node_key": "n1",
                "input_json": {
                    "user": "ping",
                    "provider_alias": "mock",
                    "model_alias": "mock-model",
                },
                "ai_budget": {"max_tokens": 8, "deadline_ms": 2000},
            },
            run={},
            context={},
            pool=None,
            ctx=None,
        )


@pytest.mark.asyncio
async def test_ai_step_structured_repair_exhaustion_raises() -> None:
    """Mock returns prose, not JSON — repair loop must exhaust to WF_AI_OUTPUT_INVALID."""
    executor = AIStepExecutor(service=_service())
    with pytest.raises(AppError, match="WF_AI_OUTPUT_INVALID"):
        await executor.execute(
            task={
                "node_key": "n1",
                "input_json": {
                    "user": "ping",
                    "provider_alias": "mock",
                    "model_alias": "mock-model",
                    "output_schema": {
                        "type": "object",
                        "required": ["company_name", "industry"],
                        "properties": {
                            "company_name": {"type": "string"},
                            "industry": {"type": "string"},
                        },
                    },
                },
                "ai_budget": {
                    "max_tokens": 32,
                    "deadline_ms": 5000,
                    "max_repair_attempts": 1,
                },
            },
            run={},
            context={},
            pool=None,
            ctx=None,
        )
