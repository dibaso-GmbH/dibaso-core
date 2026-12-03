#!/.venv/bin/python3
"""CLI tool: compile and load the query catalog.

Usage:
    .venv/bin/python3 scripts/generate_query_catalog.py \
        --database-url "$DATABASE_URL" \
        [--dry-run] [--table mdm.person] [--force-review] [--snapshot-id UUID]

Steps executed:
    1. Connect to the database (asyncpg).
    2. Run sqlalchemy_scan on framework + example metadata.
    3. Run extension_scan for CCF manifests.
    4. Compile the column_catalog + relationship_catalog.
    5. Load query specs from libs/dibaso_query_catalog/query_specs/.
    6. Compile query_catalog entries (QueryContract).
    7. Validate join safety and classification rules.
    8. Write results to DB (or print report in --dry-run mode).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import uuid
from pathlib import Path

# ---------------------------------------------------------------------------
# Resolve project root so library imports work when invoked from repo root.
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT / "libs" / "dibaso_common" / "src"))
sys.path.insert(0, str(_PROJECT_ROOT / "libs" / "dibaso_examples" / "src"))
sys.path.insert(0, str(_PROJECT_ROOT / "libs" / "dibaso_query_contracts" / "src"))
sys.path.insert(0, str(_PROJECT_ROOT / "libs" / "dibaso_query_introspection" / "src"))
sys.path.insert(0, str(_PROJECT_ROOT / "libs" / "dibaso_query_catalog" / "src"))

import asyncpg
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from dibaso_query_catalog.compiler import compile_all, load_specs_from_directory
from dibaso_query_catalog.validation import validate_spec
from dibaso_query_introspection.compile_catalog import compile_catalog
from dibaso_query_introspection.sqlalchemy_scan import audit_report, scan_metadata

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _spec_dir() -> Path:
    return _PROJECT_ROOT / "libs" / "dibaso_query_catalog" / "query_specs"


def _examples_dir() -> Path:
    return _PROJECT_ROOT / "examples"


def _print_section(title: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


# ---------------------------------------------------------------------------
# Main workflow
# ---------------------------------------------------------------------------


async def run(
    database_url: str,
    *,
    dry_run: bool = False,
    table_filter: str | None = None,
    force_review: bool = False,
    snapshot_id: str | None = None,
) -> int:
    """Execute the catalog compilation pipeline.  Returns 0 on success, 1 on error."""

    sid = snapshot_id or str(uuid.uuid4())
    snap_uuid = uuid.UUID(sid)

    # ------------------------------------------------------------------
    # 1. Introspection — scan SQLAlchemy metadata
    # ------------------------------------------------------------------
    _print_section("Step 1: SQLAlchemy metadata scan")
    fw_cols, fw_rels = scan_metadata(framework_metadata, snap_uuid)
    ex_cols, ex_rels = scan_metadata(example_metadata, snap_uuid)
    all_cols = fw_cols + ex_cols
    all_rels = fw_rels + ex_rels

    if table_filter:
        all_cols = [c for c in all_cols if c.table_fqn == table_filter]
        all_rels = [r for r in all_rels if r.source_table == table_filter]

    print(f"  Columns scanned : {len(all_cols)}")
    print(f"  Relationships   : {len(all_rels)}")

    # Audit — check for missing metadata
    fw_report = audit_report(framework_metadata, "framework")
    ex_report = audit_report(example_metadata, "example")
    all_report = fw_report + "\n" + ex_report
    problem_lines = [
        line
        for line in all_report.splitlines()
        if "MISSING" in line.upper() or "incomplete" in line.lower()
    ]
    if problem_lines:
        _print_section("Audit warnings")
        for line in problem_lines:
            print(f"  {line}")
    else:
        print("  Audit           : all columns have complete metadata.")

    # ------------------------------------------------------------------
    # 2. Load + compile query specs
    # ------------------------------------------------------------------
    _print_section("Step 2: Load and compile query specs")
    specs = load_specs_from_directory(_spec_dir())
    print(f"  Specs loaded    : {len(specs)}")

    contracts = compile_all(specs, snap_uuid)
    print(f"  Contracts built : {len(contracts)}")

    # ------------------------------------------------------------------
    # 3. Validation
    # ------------------------------------------------------------------
    _print_section("Step 3: Validation (join safety + classification)")
    # Build relationship lookup from catalog entries
    rel_lookup = {
        f"{r.source_table_fqn}.{r.source_column}->{r.target_table_fqn}.{r.target_column}": r
        for r in all_rels
    }

    errors: list[str] = []
    for spec in specs:
        result = validate_spec(spec, declared_relationships=rel_lookup)
        if result.violations:
            for e in result.violations:
                errors.append(f"  {spec.query_key}: {e}")
        if force_review and result.approval_method != "HUMAN_HITL":
            # Only informational — force-review doesn't change output
            print(f"  INFO: {spec.query_key} → {result.approval_method}")

    if errors:
        print(f"  Validation errors ({len(errors)}):")
        for e in errors:
            print(e)
        if not dry_run:
            print("\n  ❌ Aborting — fix validation errors first.")
            return 1
    else:
        print("  ✔ All specs passed validation.")

    # ------------------------------------------------------------------
    # 4. Write to database (or dry-run report)
    # ------------------------------------------------------------------
    if dry_run:
        _print_section("Dry-run report")
        print(f"  Snapshot ID     : {sid}")
        print(f"  Columns         : {len(all_cols)}")
        print(f"  Relationships   : {len(all_rels)}")
        print(f"  Query contracts : {len(contracts)}")
        print()
        for c in contracts:
            approval = "AUTO"
            for spec in specs:
                if spec.query_key == c.query_key:
                    vr = validate_spec(spec, declared_relationships=rel_lookup)
                    approval = vr.approval_method
                    break
            print(
                f"    {c.query_key} v{c.query_version_ordinal}  approval={approval}  hash={c.sha256[:12]}…"
            )
        print("\n  (dry-run — nothing was written to the database)")
        return 0

    _print_section("Step 4: Write to database")
    conn = await asyncpg.connect(database_url)
    try:
        async with conn.transaction():
            await compile_catalog(
                conn,
                framework_metadata=framework_metadata,
                example_metadata=example_metadata,
                snapshot_id=sid,
                examples_dir=str(_examples_dir()),
            )
            print("  Column/relationship catalog compiled.")

            # Insert query contracts
            for c in contracts:
                await conn.execute(
                    """
                    INSERT INTO platform.query_catalog
                        (tenant_id, snapshot_id, query_key, query_version_ordinal,
                         query_class, base_table, compiled_sql, projection_columns,
                         join_graph, classification_summary, compiled_hash, status)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
                    ON CONFLICT (snapshot_id, query_key, query_version_ordinal) DO UPDATE SET
                        compiled_sql = EXCLUDED.compiled_sql,
                        projection_columns = EXCLUDED.projection_columns,
                        join_graph = EXCLUDED.join_graph,
                        classification_summary = EXCLUDED.classification_summary,
                        compiled_hash = EXCLUDED.compiled_hash,
                        status = EXCLUDED.status,
                        updated_at = now()
                    """,
                    None,  # tenant_id (platform scope)
                    sid,
                    c.query_key,
                    c.query_version_ordinal,
                    c.query_class.value,
                    c.query_key.split("/")[0] if "/" in c.query_key else c.query_key,
                    c.sql_text,
                    json.dumps(c.param_spec),
                    json.dumps([]),  # join_graph placeholder
                    json.dumps({"classification": c.classification.value}),
                    c.sha256,
                    "APPROVED",
                )
            print(f"  {len(contracts)} query contracts written (snapshot {sid[:12]}…).")
    finally:
        await conn.close()

    print("\n  ✔ Catalog compilation complete.")
    return 0


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compile and load the Dibaso query catalog.",
    )
    parser.add_argument(
        "--database-url",
        default=os.getenv("DATABASE_URL") or os.getenv("DIBASO_ALEMBIC_DATABASE_URL"),
        help="PostgreSQL connection URL (default: $DATABASE_URL or $DIBASO_ALEMBIC_DATABASE_URL)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print compilation report without writing to the database.",
    )
    parser.add_argument(
        "--table",
        dest="table_filter",
        default=None,
        help="Filter to a single table FQN, e.g. mdm.person.",
    )
    parser.add_argument(
        "--force-review",
        action="store_true",
        help="Print approval method for every spec (informational).",
    )
    parser.add_argument(
        "--snapshot-id",
        default=None,
        help="Explicit snapshot ID (default: auto-generated UUID).",
    )

    args = parser.parse_args()

    if not args.dry_run and not args.database_url:
        parser.error(
            "--database-url is required (or set DATABASE_URL / DIBASO_ALEMBIC_DATABASE_URL)"
        )

    if args.dry_run and not args.database_url:
        # Allow dry-run without DB connection
        rc = asyncio.run(
            run(
                database_url="",
                dry_run=True,
                table_filter=args.table_filter,
                force_review=args.force_review,
                snapshot_id=args.snapshot_id,
            )
        )
    else:
        rc = asyncio.run(
            run(
                database_url=args.database_url,
                dry_run=args.dry_run,
                table_filter=args.table_filter,
                force_review=args.force_review,
                snapshot_id=args.snapshot_id,
            )
        )

    sys.exit(rc)


if __name__ == "__main__":
    main()
