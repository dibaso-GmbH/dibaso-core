"""Live integration test against on-prem vLLM endpoint.

Skipped unless DIBASO_AI_LIVE=1 is set. Reads endpoint config from
the standard DIBASO_AI_* env vars (see .env). Default target during
development:
    DIBASO_AI_BASE_URL=http://10.2.12.21:8000/v1
    DIBASO_AI_MODEL_ALIAS=cyankiwi/Mistral-Small-4-119B-2603-AWQ-4bit
    DIBASO_AI_API_KEY=EMPTY

Run:
    DIBASO_AI_LIVE=1 .venv/bin/python -m pytest \\
        tests/integration/test_ai_step_executor_onprem.py -v -s
"""

from __future__ import annotations

import os

import pytest
from dibaso_workflows.executors.ai_step import AIStepExecutor

pytestmark = pytest.mark.skipif(
    os.getenv("DIBASO_AI_LIVE", "0").strip() not in {"1", "true", "True"},
    reason="DIBASO_AI_LIVE not set; skipping live on-prem AI test.",
)


@pytest.mark.asyncio
async def test_ai_step_live_smoke() -> None:
    """Smoke test: unstructured chat against the configured live endpoint."""
    executor = AIStepExecutor()
    result = await executor.execute(
        task={
            "node_key": "live_smoke",
            "input_json": {
                "mapping": {
                    "system": "You are a terse assistant. Reply with exactly one word.",
                    "user": "Reply with the single word: pong",
                    "provider_alias": os.getenv("DIBASO_AI_PROVIDER_ALIAS", "vllm_remote"),
                    "model_alias": os.getenv("DIBASO_AI_MODEL_ALIAS"),
                    "ai_budget": {"max_tokens": 8, "deadline_ms": 60000, "temperature": 0.0},
                }
            },
        },
        run={},
        context={},
        pool=None,
        ctx=None,
    )
    assert result.output_json is not None
    text = (result.output_json["text"] or "").strip().lower()
    assert "pong" in text, f"unexpected reply: {result.output_json}"
    usage = result.output_json["usage"]
    assert (usage.get("total_tokens") or 0) > 0


@pytest.mark.asyncio
async def test_ai_step_live_structured_extract() -> None:
    """Structured-output extraction against the live endpoint with repair loop."""
    schema = {
        "type": "object",
        "required": ["company_name", "industry", "headquarters_country"],
        "properties": {
            "company_name": {"type": "string"},
            "industry": {"type": "string"},
            "headquarters_country": {"type": "string"},
        },
        "additionalProperties": False,
    }
    text = (
        "ACME Robotics is a Swiss industrial automation company headquartered "
        "in Zurich, Switzerland, specializing in factory robots."
    )
    executor = AIStepExecutor()
    result = await executor.execute(
        task={
            "node_key": "live_extract",
            "input_json": {
                "mapping": {
                    "system": "Extract structured company facts from the user's text.",
                    "user": text,
                    "provider_alias": os.getenv("DIBASO_AI_PROVIDER_ALIAS", "vllm_remote"),
                    "model_alias": os.getenv("DIBASO_AI_MODEL_ALIAS"),
                    "output_schema": schema,
                    "ai_budget": {
                        "max_tokens": 256,
                        "deadline_ms": 90000,
                        "max_repair_attempts": 2,
                        "temperature": 0.0,
                    },
                }
            },
        },
        run={},
        context={},
        pool=None,
        ctx=None,
    )
    assert result.output_json is not None
    structured = result.output_json["structured"]
    assert isinstance(structured, dict)
    assert "company_name" in structured
    assert "industry" in structured
    assert "headquarters_country" in structured
    assert "acme" in structured["company_name"].lower()
