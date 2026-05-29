"""Demo seed runner (plan 162 R3).

Applies each active extension capsule's declared ``artifacts.demo_seed`` SQL
file after schema migrations have run. This populates the fully functional
demo environment (e.g. bank-account rows for the merged "Bankkonten" tab).

Gated by the ``DIBASO_DEMO_SEED`` environment variable so production
migrator runs never seed demo data. Each seed file must be idempotent
(``ON CONFLICT DO NOTHING``) because the migrator may run repeatedly.

Discovery is capsule-driven: every ``examples/*/extension.manifest.json``
that declares ``artifacts.demo_seed`` contributes its seed. This keeps demo
data encapsulated inside the owning extension rather than in core infra.
"""

from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

from dibaso_common.db.pool import create_pool, load_database_dsn

_EXAMPLES_ROOT = Path(__file__).resolve().parents[4] / "examples"


def _enabled() -> bool:
    return os.environ.get("DIBASO_DEMO_SEED", "0").lower() in {"1", "true", "yes"}


def _discover_seed_files() -> list[Path]:
    seeds: list[Path] = []
    for manifest_path in sorted(_EXAMPLES_ROOT.glob("*/extension.manifest.json")):
        try:
            manifest = json.loads(manifest_path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        rel = (manifest.get("artifacts") or {}).get("demo_seed")
        if not rel:
            continue
        seed_path = manifest_path.parent / rel
        if seed_path.is_file():
            seeds.append(seed_path)
    return seeds


async def _apply(seed_files: list[Path]) -> int:
    if not seed_files:
        return 0
    dsn = load_database_dsn()
    pool = await create_pool(dsn, min_size=1, max_size=2)
    applied = 0
    try:
        async with pool.acquire() as conn:
            for seed_path in seed_files:
                sql = seed_path.read_text()
                await conn.execute(sql)
                applied += 1
                print(f"[seed_demo] applied {seed_path}")
    finally:
        await pool.close()
    return applied


def main() -> None:
    if not _enabled():
        print("[seed_demo] DIBASO_DEMO_SEED not set; skipping demo seed.")
        return
    seed_files = _discover_seed_files()
    count = asyncio.run(_apply(seed_files))
    print(f"[seed_demo] done ({count} seed file(s) applied).")


if __name__ == "__main__":
    main()
