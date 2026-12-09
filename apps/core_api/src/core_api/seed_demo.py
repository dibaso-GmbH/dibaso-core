"""Migrator step: apply each example capsule's idempotent ``artifacts.demo_seed`` SQL when
``DIBASO_DEMO_SEED`` is set."""

import asyncio
import json
import os
from pathlib import Path

from dibaso_common.db.pool import create_pool, load_database_dsn


def _discover_seed_files() -> list[Path]:
    seeds: list[Path] = []
    examples_root = Path(__file__).resolve().parents[4] / "examples"
    for manifest_path in sorted(examples_root.glob("*/extension.manifest.json")):
        try:
            manifest = json.loads(manifest_path.read_text())
        except OSError, json.JSONDecodeError:
            continue
        rel = (manifest.get("artifacts") or {}).get("demo_seed")
        if rel and (seed_path := manifest_path.parent / rel).is_file():
            seeds.append(seed_path)
    return seeds


async def _apply(seed_files: list[Path]) -> int:
    if not seed_files:
        return 0
    pool = await create_pool(load_database_dsn(), min_size=1, max_size=2)
    try:
        async with pool.acquire() as conn:
            for seed_path in seed_files:
                await conn.execute(seed_path.read_text())
                print(f"[seed_demo] applied {seed_path}")
    finally:
        await pool.close()
    return len(seed_files)


def main() -> None:
    if os.environ.get("DIBASO_DEMO_SEED", "0").lower() not in {"1", "true", "yes"}:
        print("[seed_demo] DIBASO_DEMO_SEED not set; skipping demo seed.")
        return
    count = asyncio.run(_apply(_discover_seed_files()))
    print(f"[seed_demo] done ({count} seed file(s) applied).")


if __name__ == "__main__":
    main()
