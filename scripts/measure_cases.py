#!/.venv/bin/python3
"""Print the measure of plan 213 (M1, M3) for one tenant, workflow definition and period: the counts, then one line per human task node, gateway and reason with the number of tasks and the median wait in seconds; no row, no name and no actor.

DATABASE_URL=... .venv/bin/python3 scripts/measure_cases.py --tenant UUID --slug einvoice-inbound
    --since 2027-01-01 --until 2027-02-01

The URL comes only from the environment, so it is not in the process list. Each transaction is read-only.
"""

import argparse
import asyncio
import os
import statistics
import uuid
from collections import defaultdict
from dataclasses import fields
from datetime import UTC, date, datetime, time

import asyncpg
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.measure import measure_cases


async def main() -> None:
    parser = argparse.ArgumentParser(description="Print the cases with and without a person.")
    parser.add_argument("--tenant", type=uuid.UUID, required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument(
        "--since", type=date.fromisoformat, required=True, help="UTC day, included."
    )
    parser.add_argument(
        "--until", type=date.fromisoformat, required=True, help="UTC day, excluded."
    )
    args = parser.parse_args()
    if not (database_url := os.getenv("DATABASE_URL")):
        parser.error("set DATABASE_URL")
    since, until = (datetime.combine(day, time(), UTC) for day in (args.since, args.until))
    ctx = SecurityContext(
        subject="measure",
        tenant_id=args.tenant,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset(),
        claims={},
    )
    async with asyncpg.create_pool(
        database_url,
        min_size=1,
        max_size=1,
        server_settings={"default_transaction_read_only": "on"},
    ) as pool:
        measure = await measure_cases(pool, ctx, args.slug, since, until)
    waits = defaultdict(list)
    for task in measure.human_tasks:
        reason = "; ".join(task.reason) if task.reason else "unknown"
        waits[task.node_key, task.gateway, reason].append(task.wait_seconds)
    for f in fields(measure):
        if f.name != "human_tasks":
            print(f"{f.name}: {getattr(measure, f.name)}")
    for (node, gateway, reason), w in sorted(waits.items(), key=str):
        line = (
            f"human_task: node={node} gateway={gateway} reason={reason} tasks={len(w)}"
            f" median_wait_seconds={statistics.median(w):.0f}"
        )
        print("".join(c if c.isprintable() else f"\\x{ord(c):02x}" for c in line))


if __name__ == "__main__":
    asyncio.run(main())
