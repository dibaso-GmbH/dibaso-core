#!/.venv/bin/python3
"""Backfill surname_norm, given_names_norm, given_name_tokens, title and surname_cologne on mdm.person
rows that have a full_name_key but no surname_norm; the mdm.person trigger then fills the other
phonetic columns.

    .venv/bin/python3 scripts/backfill_phonetic_columns.py [--database-url URL] [--batch-size 500]
"""

import argparse
import json
import logging
from uuid import UUID

import psycopg
from dibaso_common.db.pool import load_database_dsn
from dibaso_examples.rust_hooks import PythonFallbackNormalizer

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s %(message)s")
log = logging.getLogger(__name__)
PENDING = "FROM mdm.person WHERE full_name_key IS NOT NULL AND surname_norm IS NULL"


def _fields(normalizer: PythonFallbackNormalizer, full_name_key: str) -> dict | None:
    """Name fields from a 'first|last' key, or None if it is not one."""
    first, sep, last = full_name_key.partition("|")
    if not sep or not (first or last):
        return None
    norm = normalizer.normalize(
        country_code="XX", street_line="", postal_code="", city="", first_name=first, last_name=last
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
    normalizer = PythonFallbackNormalizer()
    with psycopg.connect(database_url) as conn:
        total = conn.execute(f"SELECT count(*) {PENDING}").fetchone()[0]
        log.info("Rows needing backfill: %d", total)
        if total == 0:
            log.info("Nothing to do — all rows already have surname_norm populated.")
            return
        processed = skipped = 0
        after = (UUID(int=0), UUID(int=0))
        while rows := conn.execute(
            f"SELECT tenant_id, party_id, full_name_key {PENDING} AND (tenant_id, party_id) > (%s, %s)"
            " ORDER BY tenant_id, party_id LIMIT %s",
            (*after, batch_size),
        ).fetchall():
            after = rows[-1][:2]
            for tenant_id, party_id, full_name_key in rows:
                fields = _fields(normalizer, full_name_key)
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
                    {**fields, "tenant_id": tenant_id, "party_id": party_id},
                )
                processed += 1
            conn.commit()
            log.info(
                "Committed batch: processed=%d, skipped=%d (of %d total)", processed, skipped, total
            )
        log.info("Backfill complete: total=%d, processed=%d, skipped=%d", total, processed, skipped)
        remaining = conn.execute(f"SELECT count(*) {PENDING}").fetchone()[0]
        if remaining == 0:
            log.info("Verification passed: no NULL surname_norm rows remain.")
        else:
            log.warning(
                "Verification: %d rows still have NULL surname_norm (may have unparseable full_name_key).",
                remaining,
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill phonetic columns on mdm.person")
    parser.add_argument("--database-url", help="PostgreSQL connection string")
    parser.add_argument(
        "--batch-size", type=int, default=500, help="Rows per commit batch (default: 500)"
    )
    args = parser.parse_args()
    backfill(args.database_url or load_database_dsn().to_url(), args.batch_size)


if __name__ == "__main__":
    main()
