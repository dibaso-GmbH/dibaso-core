"""Scheduled load of official reference addresses (plan 192).

Every ``DIBASO_REFERENCE_ADDRESS_INTERVAL_S`` seconds (default one day) each country configured in
``DIBASO_REFERENCE_ADDRESS_SOURCES`` is fetched and loaded through ``dibaso_address``; a failing
country is logged and does not stop the others. Without configured sources the loop only sleeps.
"""

from __future__ import annotations

import asyncio
import logging
import tempfile
from pathlib import Path

import asyncpg
from dibaso_address import importer, sources
from dibaso_common.settings import get_setting

log = logging.getLogger("job-worker")


async def reference_address_loop(pool: asyncpg.Pool) -> None:
    interval = float(get_setting("DIBASO_REFERENCE_ADDRESS_INTERVAL_S", "86400"))
    while True:
        for country, source in sources.configured().items():
            try:
                with tempfile.TemporaryDirectory() as workdir:
                    fetched = await sources.fetch(country, source, Path(workdir))
                    async with pool.acquire() as conn:
                        load_id = await importer.load(conn, country, fetched)
                log.info("reference_address_loaded", extra={"country": country, "load_id": load_id})
            except Exception:
                log.exception("reference_address_load_failed", extra={"country": country})
        await asyncio.sleep(interval)
