#!/.venv/bin/python3
"""Backfill phonetic/normalization columns on existing mdm.person rows.

Reads rows where surname_norm IS NULL (but full_name_key is populated),
runs the PythonFallbackNormalizer to compute surname_norm, given_names_norm,
given_name_tokens, title, and surname_cologne, then UPDATEs in batches.

The PostgreSQL trigger on mdm.person fires on UPDATE of surname_norm and
automatically populates surname_dm, surname_dmetaphone, surname_dmetaphone_alt.

Usage:
    .venv/bin/python3 scripts/backfill_phonetic_columns.py --database-url "$DIBASO_DATABASE_URL"
    .venv/bin/python3 scripts/backfill_phonetic_columns.py --batch-size 1000

Environment:
    DIBASO_DATABASE_URL  PostgreSQL connection string (fallback from settings.toml)
"""

from __future__ import annotations

import argparse
import json
import logging

import psycopg

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s %(message)s")
log = logging.getLogger(__name__)


def _get_database_url(cli_url: str | None) -> str:
    if cli_url:
        return cli_url
    from dibaso_common.db.pool import load_database_dsn

    return load_database_dsn().to_url()


def _normalize_from_name_key(full_name_key: str) -> dict | None:
    """Split full_name_key on '|' and run the normalizer to get phonetic fields."""
    from dibaso_examples.rust_hooks import PythonFallbackNormalizer

    parts = full_name_key.split("|", 1)
    if len(parts) != 2:
        return None
    first_key, last_key = parts
    if not first_key and not last_key:
        return None

    normalizer = PythonFallbackNormalizer()
    # We only need the name fields — address is irrelevant for backfill.
    norm = normalizer.normalize(
        country_code="XX",
        street_line="",
        postal_code="",
        city="",
        first_name=first_key,
        last_name=last_key,
    )
    return {
        "surname_norm": norm.surname_norm,
        "given_names_norm": norm.given_names_norm,
        "given_name_tokens": json.dumps(
            [{"token": t.token, "is_initial": t.is_initial} for t in norm.given_name_tokens]
        ),
        "surname_cologne": norm.surname_cologne,
        "title": norm.title or None,
    }


def backfill(database_url: str, batch_size: int) -> None:
    with psycopg.connect(database_url) as conn:
        # Count total rows needing backfill
        total = conn.execute(
            "SELECT count(*) FROM mdm.person WHERE full_name_key IS NOT NULL AND surname_norm IS NULL"
        ).fetchone()[0]
        log.info("Rows needing backfill: %d", total)
        if total == 0:
            log.info("Nothing to do — all rows already have surname_norm populated.")
            return

        processed = 0
        skipped = 0

        while True:
            rows = conn.execute(
                """
                SELECT tenant_id, party_id, full_name_key
                FROM mdm.person
                WHERE full_name_key IS NOT NULL AND surname_norm IS NULL
                LIMIT %s
                """,
                (batch_size,),
            ).fetchall()
            if not rows:
                break

            for row in rows:
                tenant_id, party_id, full_name_key = row
                if not full_name_key or "|" not in full_name_key:
                    skipped += 1
                    continue

                fields = _normalize_from_name_key(full_name_key)
                if fields is None:
                    skipped += 1
                    continue

                conn.execute(
                    """
                    UPDATE mdm.person
                    SET surname_norm = %(surname_norm)s,
                        given_names_norm = %(given_names_norm)s,
                        given_name_tokens = %(given_name_tokens)s::jsonb,
                        surname_cologne = %(surname_cologne)s,
                        title = %(title)s
                    WHERE tenant_id = %(tenant_id)s AND party_id = %(party_id)s
                      AND surname_norm IS NULL
                    """,
                    {
                        **fields,
                        "tenant_id": tenant_id,
                        "party_id": party_id,
                    },
                )
                processed += 1

            conn.commit()
            log.info(
                "Committed batch: processed=%d, skipped=%d (of %d total)", processed, skipped, total
            )

        log.info("Backfill complete: total=%d, processed=%d, skipped=%d", total, processed, skipped)

        # Verify
        remaining = conn.execute(
            "SELECT count(*) FROM mdm.person WHERE full_name_key IS NOT NULL AND surname_norm IS NULL"
        ).fetchone()[0]
        if remaining == 0:
            log.info("Verification passed: no NULL surname_norm rows remain.")
        else:
            log.warning(
                "Verification: %d rows still have NULL surname_norm (may have unparseable full_name_key).",
                remaining,
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill phonetic columns on mdm.person")
    parser.add_argument("--database-url", default=None, help="PostgreSQL connection string")
    parser.add_argument(
        "--batch-size", type=int, default=500, help="Rows per commit batch (default: 500)"
    )
    args = parser.parse_args()

    database_url = _get_database_url(args.database_url)
    backfill(database_url, args.batch_size)


if __name__ == "__main__":
    main()
