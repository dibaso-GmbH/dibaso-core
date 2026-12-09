"""Unit tests for AIStepExecutor — uses the in-process vLLM-compatible mock.

These tests do not touch the network. They wire AIStepExecutor against
``dibaso_testkit.vllm_openai_mock`` via ``provider_from_asgi_app``.
"""

import pytest
from dibaso_common.errors import AppError
from dibaso_workflows.executors.ai_step import AIStepExecutor


@pytest.mark.asyncio
async def test_ai_step_unstructured_returns_text(mock_ai_service) -> None:
    executor = AIStepExecutor(service=mock_ai_service())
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
async def test_ai_step_missing_user_raises(mock_ai_service) -> None:
    executor = AIStepExecutor(service=mock_ai_service())
    with pytest.raises(AppError, match="WF_AI_MISSING_PROMPT"):
        await executor.execute(
            task={"node_key": "n1", "input_json": {}},
            run={},
            context={},
            pool=None,
            ctx=None,
        )


@pytest.mark.asyncio
async def test_ai_step_provider_failure_maps_to_apperror(mock_ai_service) -> None:
    """Mock in 'upstream_5xx' mode returns 5xx — must surface as WF_AI_PROVIDER_FAILED."""
    executor = AIStepExecutor(service=mock_ai_service("upstream_5xx"))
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
async def test_ai_step_structured_repair_exhaustion_raises(mock_ai_service) -> None:
    """Mock returns prose, not JSON — repair loop must exhaust to WF_AI_OUTPUT_INVALID."""
    executor = AIStepExecutor(service=mock_ai_service())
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
