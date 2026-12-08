#!/.venv/bin/python3
"""Idempotently load GeoNames populated places and their alternate names into mdm.semantic_place(_alias).

    .venv/bin/python3 scripts/import_geonames_aliases.py --countries CH,DE,AT [--database-url URL]

Downloads are cached in data/geonames/. Setup: docs/development/geonames_setup.md.
"""

import argparse
import csv
import io
import os
import zipfile
from collections.abc import Iterator
from itertools import batched
from pathlib import Path
from urllib.request import urlretrieve

import psycopg
from dibaso_common.db.pool import load_database_dsn

GEONAMES_DUMP_BASE = "https://download.geonames.org/export/dump"
DEFAULT_COUNTRIES = ["CH", "DE", "AT"]
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "geonames"
SKIPPED_LANGUAGES = {"iata", "icao", "post", "link", "faac", "wkdt", "unlc"}


def _rows(name: str, member: str) -> Iterator[list[str]]:
    """Tab-separated rows of member inside the cached (downloaded on first use) name.zip."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DATA_DIR / f"{name}.zip"
    if not zip_path.exists():
        print(f"Downloading {GEONAMES_DUMP_BASE}/{name}.zip ...")
        urlretrieve(f"{GEONAMES_DUMP_BASE}/{name}.zip", zip_path)  # noqa: S310 — trusted GeoNames URL
    with zipfile.ZipFile(zip_path) as zf, zf.open(member) as f:
        yield from csv.reader(io.TextIOWrapper(f, encoding="utf-8"), delimiter="\t")


def load_places(conn: psycopg.Connection, countries: list[str]) -> set[int]:
    place_ids: set[int] = set()
    for cc in countries:
        places = (
            (
                int(r[0]),
                r[1],
                r[8],
                r[6],
                r[7],
                float(r[4]) if r[4] else None,
                float(r[5]) if r[5] else None,
            )
            for r in _rows(cc, f"{cc}.txt")
            if len(r) >= 9 and r[6] == "P"
        )
        for batch in batched(places, 5000, strict=False):
            place_ids.update(p[0] for p in batch)
            with conn.cursor() as cur:
                cur.executemany(
                    """
                    INSERT INTO mdm.semantic_place
                        (place_id, canonical_name, country_code, feature_class, feature_code, latitude, longitude)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (place_id) DO UPDATE SET
                        canonical_name = EXCLUDED.canonical_name,
                        country_code = EXCLUDED.country_code
                    """,
                    batch,
                )
            conn.commit()
        print(f"  {cc}: loaded places, total so far: {len(place_ids)}")
    return place_ids


def load_alternate_names(conn: psycopg.Connection, place_ids: set[int]) -> int:
    """Replace the aliases of each batch's places; skips IATA/ICAO/postal/link pseudo-languages."""
    aliases = (
        (int(r[1]), r[3], r[2], r[4:5] == ["1"], r[6:7] == ["1"], r[7:8] == ["1"])
        for r in _rows("alternateNamesV2", "alternateNamesV2.txt")
        if len(r) >= 4 and int(r[1]) in place_ids and r[2] not in SKIPPED_LANGUAGES
    )
    count = 0
    for batch in batched(aliases, 5000, strict=False):
        count += len(batch)
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM mdm.semantic_place_alias WHERE place_id = ANY(%s)",
                (list({row[0] for row in batch}),),
            )
            cur.executemany(
                """
                INSERT INTO mdm.semantic_place_alias
                    (place_id, alias, language_code, is_preferred, is_colloquial, is_historic)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                batch,
            )
        conn.commit()
    print(f"  Loaded {count} alternate names")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Import GeoNames place aliases")
    parser.add_argument(
        "--countries",
        default=",".join(DEFAULT_COUNTRIES),
        help=f"Comma-separated country codes (default: {','.join(DEFAULT_COUNTRIES)})",
    )
    parser.add_argument(
        "--database-url",
        default=os.environ.get("DIBASO_DATABASE_URL"),
        help="PostgreSQL connection URL (default: from settings.toml / POSTGRES_* env vars)",
    )
    args = parser.parse_args()
    countries = [c.strip().upper() for c in args.countries.split(",")]
    print(f"Importing GeoNames aliases for: {', '.join(countries)}")
    with psycopg.connect(args.database_url or load_database_dsn().to_url()) as conn:
        load_alternate_names(conn, load_places(conn, countries))
    print("Done.")


if __name__ == "__main__":
    main()
