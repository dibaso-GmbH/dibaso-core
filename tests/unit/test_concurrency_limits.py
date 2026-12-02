import pytest
from dibaso_ai_runtime.concurrency import ConcurrencyRegistry
from dibaso_ai_runtime.errors import AIRuntimeError


@pytest.mark.asyncio
async def test_concurrency_reject_mode_rejects_when_full():
    reg = ConcurrencyRegistry(service_name="svc")
    sem = reg.get("p", "m", "op", 1)
    await sem.acquire()
    try:
        with pytest.raises(AIRuntimeError):
            async with reg.acquire("p", "m", "op", limit=1, mode="reject"):
                pass
    finally:
        sem.release()
