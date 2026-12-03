from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg

logger = logging.getLogger(__name__)


def stable_hash(payload: dict[str, Any]) -> str:
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


@log_call("publish_snapshot")
async def publish_snapshot(
    conn: asyncpg.Connection,
    snapshot_id: str,
    bundle_id: str,
    bundle_version: str,
    *,
    activation_id: str | None = None,
) -> dict[str, Any]:
    """Mark an extension snapshot as the active runtime snapshot.

    Sets ``is_active = TRUE`` on the given snapshot and deactivates any
    previously active snapshot for the same bundle.

    Returns a summary dict including the snapshot_id and publication status.
    """
    # Deactivate previous active snapshot for this bundle
    await conn.execute(
        """
        UPDATE platform.extension_snapshot
           SET is_active = FALSE
         WHERE bundle_id = $1
           AND is_active = TRUE
           AND snapshot_id != $2::uuid
        """,
        bundle_id,
        snapshot_id,
    )

    # Activate the new snapshot
    await conn.execute(
        """
        UPDATE platform.extension_snapshot
           SET is_active = TRUE
         WHERE snapshot_id = $1::uuid
        """,
        snapshot_id,
    )

    logger.info(
        "snapshot_published",
        extra={
            "snapshot_id": snapshot_id,
            "bundle_id": bundle_id,
            "bundle_version": bundle_version,
            "activation_id": activation_id,
        },
    )

    return {
        "snapshot_id": snapshot_id,
        "bundle_id": bundle_id,
        "bundle_version": bundle_version,
        "published": True,
    }
