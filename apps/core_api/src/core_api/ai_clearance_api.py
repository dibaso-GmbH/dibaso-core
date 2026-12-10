"""AI clearance routes (plan 199 C2): tenant admins read what models received, per purpose, recipient, zone and field.

Read from the AI_DATA_CLEARANCE rows of audit.event_log; the source for the tenant's record of processing.
"""

from datetime import date
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.security.deps import require_any_role
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/v1/ai/clearance", tags=["ai-clearance"])
_admin = require_any_role("tenant_admin")
_pool: Any = None
_SQL = """
SELECT object_type AS purpose, object_id AS name, payload->>'zone' AS zone,
       coalesce(payload->>'client', (payload->>'provider') || '/' || (payload->>'model'))
         AS recipient,
       c.key AS field, c.value->>'classification' AS classification, c.value->>'level' AS level,
       count(*) AS calls,
       count(*) FILTER (WHERE NOT payload->'withheld' ? c.key) AS calls_sent,
       coalesce(sum((c.value->>'count')::int) FILTER (WHERE NOT payload->'withheld' ? c.key), 0)
         AS values_sent,
       min(occurred_at) AS first_at, max(occurred_at) AS last_at
FROM audit.event_log, jsonb_each(payload->'columns') c
WHERE tenant_id = $1 AND event_type = 'AI_DATA_CLEARANCE' AND occurred_at >= $2::date
GROUP BY 1, 2, 3, 4, 5, 6, 7
ORDER BY 1, 2, 3, 4, 5
"""


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


@router.get("/disclosures")
async def get_disclosures(since: date, ctx: SecurityContext = Depends(_admin)) -> dict[str, Any]:
    async with rls_connection(_pool, ctx) as conn:
        return {
            "since": since,
            "rows": [dict(row) for row in await conn.fetch(_SQL, ctx.tenant_id, since)],
        }
