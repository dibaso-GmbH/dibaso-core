"""The reference address loop runs the address-ref backfill every cycle and survives its failure."""

import asyncio

import pytest
from job_worker import reference_address_jobs


@pytest.mark.parametrize("fails", [False, True])
async def test_loop_runs_backfill_each_cycle(monkeypatch, fails):
    calls = []

    async def backfill(pool):
        calls.append(pool)
        if fails:
            raise RuntimeError("backfill")

    async def stop(_interval):
        raise asyncio.CancelledError

    monkeypatch.setattr(reference_address_jobs.sources, "configured", dict)
    monkeypatch.setattr(reference_address_jobs.asyncio, "sleep", stop)
    with pytest.raises(asyncio.CancelledError):
        await reference_address_jobs.reference_address_loop("pool", backfill)
    assert calls == ["pool"]
