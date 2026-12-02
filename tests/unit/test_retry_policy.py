import pytest
from dibaso_ai_runtime.errors import AIRuntimeError
from dibaso_ai_runtime.models import RetryPolicy
from dibaso_ai_runtime.retry import retry_async


@pytest.mark.asyncio
async def test_retry_async_retries_retryable():
    state = {"n": 0}

    async def fn():
        state["n"] += 1
        if state["n"] < 2:
            raise AIRuntimeError("AI_TIMEOUT", "timeout", retryable=True)
        return "ok"

    out = await retry_async(
        fn,
        policy=RetryPolicy(max_attempts=2, base_delay_seconds=0, max_delay_seconds=0, jitter=False),
        service="svc",
        provider_alias="p",
        model_alias="m",
        operation="op",
    )
    assert out == "ok"
    assert state["n"] == 2
