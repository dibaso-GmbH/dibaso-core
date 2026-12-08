#!/.venv/bin/python3
"""Compile the query catalog from SQLAlchemy metadata and query specs into an extension snapshot.

    .venv/bin/python3 scripts/generate_query_catalog.py [--database-url URL] [--dry-run]
        [--table mdm.person] [--force-review] [--snapshot-id UUID]

Without --snapshot-id the newest active platform.extension_snapshot is used. Contracts are
written PENDING; specs whose revision is already in the snapshot are skipped.
"""

import argparse
import asyncio
import os
import sys
import uuid
from pathlib import Path

import asyncpg
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from dibaso_query_catalog.compiler import compile_all, load_specs_from_directory
from dibaso_query_catalog.repository import insert_compiled
from dibaso_query_catalog.validation import validate_spec
from dibaso_query_introspection.compile_catalog import compile_catalog
from dibaso_query_introspection.sqlalchemy_scan import scan_metadata

SPEC_DIR = Path(__file__).resolve().parents[1] / "libs" / "dibaso_query_catalog" / "query_specs"


def _print_section(title: str) -> None:
    print(f"\n{'=' * 60}\n  {title}\n{'=' * 60}")


async def run(
    database_url: str,
    *,
    dry_run: bool = False,
    table_filter: str | None = None,
    force_review: bool = False,
    snapshot_id: uuid.UUID | None = None,
) -> int:
    """Return 0 on success, 1 on validation errors or a missing snapshot."""
    conn = None if dry_run else await asyncpg.connect(database_url)
    try:
        if conn:
            snapshot_id = await conn.fetchval(
                """SELECT snapshot_id FROM platform.extension_snapshot
                   WHERE snapshot_id = $1 OR ($1::uuid IS NULL AND is_active)
                   ORDER BY created_at DESC LIMIT 1""",
                snapshot_id,
            )
            if snapshot_id is None:
                print("  No such extension snapshot (and none active); pass --snapshot-id.")
                return 1
            existing = await conn.fetch(
                """SELECT query_key, max(query_version_ordinal) AS version,
                          array_agg(query_revision_hash) AS hashes
                   FROM platform.query_catalog WHERE effective_snapshot_id = $1
                   GROUP BY query_key""",
                snapshot_id,
            )
        else:
            snapshot_id, existing = snapshot_id or uuid.uuid4(), []

        _print_section("Step 1: SQLAlchemy metadata scan")
        cols, rels = [], []
        for meta in (framework_metadata, example_metadata):
            meta_cols, meta_rels = scan_metadata(meta, snapshot_id)
            cols += meta_cols
            rels += meta_rels
        declared = {r.relationship_id: r for r in rels}
        specs = load_specs_from_directory(SPEC_DIR)
        if table_filter:
            cols = [c for c in cols if c.table_fqn == table_filter]
            rels = [r for r in rels if r.source_table_fqn == table_filter]
            specs = [s for s in specs if s.table_fqn == table_filter]
        print(f"  Columns scanned : {len(cols)}")
        print(f"  Relationships   : {len(rels)}")

        _print_section("Step 2: Load and compile query specs")
        contracts = compile_all(
            specs, snapshot_id, existing_versions={r["query_key"]: r["version"] for r in existing}
        )
        print(f"  Specs loaded    : {len(specs)}")
        print(f"  Contracts built : {len(contracts)}")

        _print_section("Step 3: Validation (join safety + classification)")
        results = [validate_spec(s, declared_relationships=declared) for s in specs]
        errors = [
            f"  {s.query_key}: {v}"
            for s, r in zip(specs, results, strict=True)
            for v in r.violations
        ]
        if force_review:
            for s, r in zip(specs, results, strict=True):
                if r.approval_method != "HUMAN_HITL":
                    print(f"  INFO: {s.query_key} → {r.approval_method}")
        if errors:
            print(f"  Validation errors ({len(errors)}):", *errors, sep="\n")
            if not dry_run:
                print("\n  ❌ Aborting — fix validation errors first.")
                return 1
        else:
            print("  ✔ All specs passed validation.")

        if dry_run:
            _print_section("Dry-run report")
            print(f"  Snapshot ID     : {snapshot_id}")
            print(f"  Columns         : {len(cols)}")
            print(f"  Relationships   : {len(rels)}")
            print(f"  Query contracts : {len(contracts)}\n")
            for c, r in zip(contracts, results, strict=True):
                print(
                    f"    {c.query_key} v{c.query_version_ordinal}"
                    f"  approval={r.approval_method}  hash={c.sha256[:12]}…"
                )
            print("\n  (dry-run — nothing was written to the database)")
            return 0

        _print_section("Step 4: Write to database")
        async with conn.transaction():
            await compile_catalog(
                conn,
                framework_metadata=framework_metadata,
                example_metadata=example_metadata,
                snapshot_id=snapshot_id,
            )
            print("  Column/relationship catalog compiled.")
            known = {(r["query_key"], h) for r in existing for h in r["hashes"]}
            new = [c for c in contracts if (c.query_key, c.query_revision_hash) not in known]
            await insert_compiled(conn, new)
            print(f"  {len(new)} query contracts written (snapshot {snapshot_id}).")
    finally:
        if conn:
            await conn.close()

    print("\n  ✔ Catalog compilation complete.")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile and load the Dibaso query catalog.")
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL") or os.getenv("DIBASO_ALEMBIC_DATABASE_URL"),
        help="PostgreSQL URL (default: $DATABASE_URL or $DIBASO_ALEMBIC_DATABASE_URL)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report without writing.")
    parser.add_argument("--table", dest="table_filter", help="Limit to one table FQN.")
    parser.add_argument(
        "--force-review", action="store_true", help="Print every non-HITL approval method."
    )
    parser.add_argument(
        "--snapshot-id", type=uuid.UUID, help="Target snapshot (default: newest active)."
    )
    args = parser.parse_args()
    if not args.dry_run and not args.database_url:
        parser.error(
            "--database-url is required (or set DATABASE_URL / DIBASO_ALEMBIC_DATABASE_URL)"
        )
    sys.exit(
        asyncio.run(
            run(
                args.database_url,
                dry_run=args.dry_run,
                table_filter=args.table_filter,
                force_review=args.force_review,
                snapshot_id=args.snapshot_id,
            )
        )
    )


if __name__ == "__main__":
    main()
