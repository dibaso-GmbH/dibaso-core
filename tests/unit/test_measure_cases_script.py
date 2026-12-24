"""Plan 213 G2: the measure script prints each character that is not printable as an escape, because a tenant user writes the node keys and the conditions."""

import asyncio
import sys
import uuid
from contextlib import asynccontextmanager

from dibaso_workflows.measure import CaseMeasure, HumanTask

from scripts import measure_cases as script


def test_the_script_escapes_a_character_that_is_not_printable(monkeypatch, capsys):
    @asynccontextmanager
    async def pool(*_, **__):
        yield None

    async def measure(*_):
        task = HumanTask("re\x1b]0;x\x07view", "gate", ("a == 'b\x1b[2K'",), 2.0)
        return CaseMeasure(1, 0, 1, 0, 0, 0, 0, (task,))

    monkeypatch.setattr(script.asyncpg, "create_pool", pool)
    monkeypatch.setattr(script, "measure_cases", measure)
    monkeypatch.setenv("DATABASE_URL", "postgresql://unused")
    days = ["--since", "2027-01-01", "--until", "2027-01-02"]
    monkeypatch.setattr(sys, "argv", ["m", "--tenant", str(uuid.uuid4()), "--slug", "w", *days])
    asyncio.run(script.main())
    assert capsys.readouterr().out.splitlines()[-1] == (
        "human_task: node=re\\x1b]0;x\\x07view gateway=gate reason=a == 'b\\x1b[2K' tasks=1"
        " median_wait_seconds=2"
    )
