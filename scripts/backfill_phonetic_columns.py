#!/.venv/bin/python3
"""Recompute the name keys of every mdm.person row from first_name and last_name with the Rust normaliser,
after a normaliser change; the mdm.person trigger then refreshes the PG-native phonetic columns.

    .venv/bin/python3 scripts/backfill_phonetic_columns.py [--database-url URL] [--batch-size 500]
"""

import argparse
import json
import logging
from uuid import UUID

import psycopg
from dibaso_common.db.pool import load_database_dsn
from dibaso_examples.rust_hooks import RustBackedNormalizer

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s %(message)s")
log = logging.getLogger(__name__)


def _keys(normalizer: RustBackedNormalizer, first_name: str, last_name: str) -> dict:
    norm = normalizer.normalize(
        country_code="",
        street_line="",
        postal_code="",
        city="",
        first_name=first_name,
        last_name=last_name,
    )
    return {
        "full_name_key": norm.full_name_key,
        "phonetic_tokens": list(norm.phonetic_tokens),
        "surname_norm": norm.surname_norm,
        "given_names_norm": norm.given_names_norm,
        "given_name_tokens": json.dumps(
            [{"token": t.token, "is_initial": t.is_initial} for t in norm.given_name_tokens]
        ),
        "surname_cologne": norm.surname_cologne,
        "title": norm.title or None,
    }


def backfill(database_url: str, batch_size: int) -> None:
    normalizer = RustBackedNormalizer()
    updated = 0
    with psycopg.connect(database_url) as conn:
        after = (UUID(int=0), UUID(int=0))
        while rows := conn.execute(
            "SELECT tenant_id, party_id, first_name, last_name FROM mdm.person"
            " WHERE (tenant_id, party_id) > (%s, %s) ORDER BY tenant_id, party_id LIMIT %s",
            (*after, batch_size),
        ).fetchall():
            after = rows[-1][:2]
            conn.cursor().executemany(
                """
                UPDATE mdm.person
                SET full_name_key = %(full_name_key)s,
                    phonetic_tokens = %(phonetic_tokens)s,
                    surname_norm = %(surname_norm)s,
                    given_names_norm = %(given_names_norm)s,
                    given_name_tokens = %(given_name_tokens)s::jsonb,
                    surname_cologne = %(surname_cologne)s,
                    title = %(title)s
                WHERE tenant_id = %(tenant_id)s AND party_id = %(party_id)s
                """,
                [
                    {**_keys(normalizer, first, last), "tenant_id": tenant, "party_id": party}
                    for tenant, party, first, last in rows
                ],
            )
            conn.commit()
            updated += len(rows)
            log.info("Recomputed %d rows", updated)
    log.info("Backfill complete: %d rows recomputed", updated)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recompute the name keys on mdm.person")
    parser.add_argument("--database-url", help="PostgreSQL connection string")
    parser.add_argument(
        "--batch-size", type=int, default=500, help="Rows per commit batch (default: 500)"
    )
    args = parser.parse_args()
    backfill(args.database_url or load_database_dsn().to_url(), args.batch_size)


if __name__ == "__main__":
    main()
