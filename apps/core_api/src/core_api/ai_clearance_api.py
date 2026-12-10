"""AI clearance routes (plan 199 C2): what a model may read of each field, the request to release one, and what models received.

``disclosures`` reads the AI_DATA_CLEARANCE rows of audit.event_log; the source for the tenant's record of processing.
``core_api.main`` fills ``LABELS`` from the schema metadata.
"""

from datetime import date
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.security.clearance import RELEASES, ai_level
from dibaso_common.security.deps import get_security_context, require_any_role
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import read_tenant_setting
from dibaso_composition.ai_release import request_release
from fastapi import APIRouter, Depends
from pydantic import BaseModel

router = APIRouter(prefix="/v1/ai/clearance", tags=["ai-clearance"])
_admin = require_any_role("tenant_admin")
_pool: Any = None
LABELS: dict[str, tuple[str, str]] = {}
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


class ReleaseRequest(BaseModel):
    column: str
    until: date
    reason: str


@router.get("/fields")
async def get_fields(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    async with rls_connection(_pool, ctx) as conn:
        releases = await read_tenant_setting(conn, ctx.tenant_id, RELEASES, {})
    today = date.today().isoformat()
    in_force = {column: until for column, until in releases.items() if until >= today}
    return {
        "fields": [
            {
                "column": column,
                "classification": classification,
                "local": ai_level(classification, masking, "LOCAL"),
                "external": ai_level(classification, masking, "EXTERNAL", column in in_force),
                "released_until": in_force.get(column),
            }
            for column, (classification, masking) in sorted(LABELS.items())
        ]
    }


@router.post("/releases", status_code=201)
async def post_release(
    body: ReleaseRequest, ctx: SecurityContext = Depends(get_security_context)
) -> dict[str, Any]:
    return await request_release(
        _pool, ctx, LABELS, column=body.column, until=body.until, reason=body.reason
    )
