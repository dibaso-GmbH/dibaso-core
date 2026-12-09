"""Store compiled query contracts in platform.query_catalog."""

import json

import asyncpg
from dibaso_common.observability import log_call
from dibaso_query_contracts.models import QueryContract


@log_call("insert_compiled")
async def insert_compiled(pool: asyncpg.Pool, contracts: list[QueryContract]) -> None:
    await pool.executemany(
        """INSERT INTO platform.query_catalog
           (effective_snapshot_id, query_key, query_version_ordinal,
            query_class, sql_text, param_spec, sha256, query_revision_hash,
            owner_kind, owner_id, projection_mode, bundle_mode,
            classification, visibility_scope, required_capabilities,
            approval_status)
           VALUES ($1,$2,$3,$4,$5,$6::jsonb,$7,$8,$9,$10,$11,$12,$13,$14,$15::jsonb,$16)""",
        [
            (
                c.effective_snapshot_id,
                c.query_key,
                c.query_version_ordinal,
                c.query_class.value,
                c.sql_text,
                json.dumps(c.param_spec),
                c.sha256,
                c.query_revision_hash,
                c.owner_kind.value,
                c.owner_id,
                c.projection_mode.value,
                c.bundle_mode.value,
                c.classification.value,
                c.visibility_scope.value,
                json.dumps(c.required_capabilities),
                c.approval_status,
            )
            for c in contracts
        ],
    )
