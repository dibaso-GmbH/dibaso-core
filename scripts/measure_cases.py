#!/.venv/bin/python3
"""Print the measure of plan 213 (M1, M3) for one tenant, workflow definition and period: counts and wait times, no row, no name and no actor.

.venv/bin/python3 scripts/measure_cases.py --tenant UUID --slug einvoice-inbound
    --since 2027-01-01 --until 2027-02-01 [--database-url URL]
"""

import argparse
import asyncio
import os
import statistics
import uuid
from collections import defaultdict
from datetime import UTC, date, datetime, time
from typing import Any

import asyncpg
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.measure import measure_cases

COUNTS = (
    "started",
    "complete_without_person",
    "complete_with_person",
    "manual_act",
    "closed_not_complete",
    "open",
    "approved_by_system",
)


async def report(
    pool: Any, tenant_id: uuid.UUID, slug: str, since: datetime, until: datetime
) -> str:
    """The counts, then one line per human task node, gateway and reason with the number of tasks and the median wait in seconds."""
    ctx = SecurityContext(
        subject="measure",
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset(),
        claims={},
    )
    measure = await measure_cases(pool, ctx, slug, since, until)
    waits = defaultdict(list)
    for task in measure.human_tasks:
        reason = " && ".join(task.reason) if task.reason else "unknown"
        waits[task.node_key, task.gateway, reason].append(task.wait_seconds)
    lines = [f"{name}: {getattr(measure, name)}" for name in COUNTS]
    lines += [
        f"human_task: node={node} gateway={gateway} reason={reason} tasks={len(w)}"
        f" median_wait_seconds={statistics.median(w):.0f}"
        for (node, gateway, reason), w in sorted(waits.items(), key=str)
    ]
    return "\n".join(lines)


async def run(
    database_url: str, tenant_id: uuid.UUID, slug: str, since: datetime, until: datetime
) -> None:
    async with asyncpg.create_pool(database_url, min_size=1, max_size=1) as pool:
        print(await report(pool, tenant_id, slug, since, until))


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the cases with and without a person.")
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL"),
        help="PostgreSQL URL (default: $DATABASE_URL)",
    )
    parser.add_argument("--tenant", type=uuid.UUID, required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument(
        "--since", type=date.fromisoformat, required=True, help="UTC day, included."
    )
    parser.add_argument(
        "--until", type=date.fromisoformat, required=True, help="UTC day, excluded."
    )
    args = parser.parse_args()
    if not args.database_url:
        parser.error("--database-url is required (or set DATABASE_URL)")
    since, until = (datetime.combine(day, time(), UTC) for day in (args.since, args.until))
    asyncio.run(run(args.database_url, args.tenant, args.slug, since, until))


if __name__ == "__main__":
    main()
