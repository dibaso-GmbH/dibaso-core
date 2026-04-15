#!/.venv/bin/python3
"""Import GeoNames alternate place names into semantic_place / semantic_place_alias.

Usage:
    .venv/bin/python3 scripts/import_geonames_aliases.py --countries CH,DE,AT

This script downloads alternateNamesV2.zip and the relevant country files
from GeoNames, filters for populated places (feature_class='P'), and loads
them into the mdm.semantic_place / mdm.semantic_place_alias tables.

The script is idempotent — it can be re-run to update aliases.

Environment:
    DIBASO_DATABASE_URL  PostgreSQL connection string (default: from compose)

One-time setup documentation: docs/development/geonames_setup.md
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import sys
import zipfile
from pathlib import Path
from urllib.request import urlretrieve

import psycopg

from dibaso_common.db.pool import load_database_dsn

GEONAMES_DUMP_BASE = "https://download.geonames.org/export/dump"
ALTERNATE_NAMES_URL = f"{GEONAMES_DUMP_BASE}/alternateNamesV2.zip"

DEFAULT_COUNTRIES = ["CH", "DE", "AT"]

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "geonames"


def download_country_file(country_code: str) -> Path:
    """Download a GeoNames country dump (e.g. CH.zip → CH.txt)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DATA_DIR / f"{country_code}.zip"
    if not zip_path.exists():
        url = f"{GEONAMES_DUMP_BASE}/{country_code}.zip"
        print(f"Downloading {url} ...")
        urlretrieve(url, zip_path)  # noqa: S310 — trusted GeoNames URL
    return zip_path


def download_alternate_names() -> Path:
    """Download the alternateNamesV2.zip file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DATA_DIR / "alternateNamesV2.zip"
    if not zip_path.exists():
        print(f"Downloading {ALTERNATE_NAMES_URL} ...")
        urlretrieve(ALTERNATE_NAMES_URL, zip_path)  # noqa: S310 — trusted GeoNames URL
    return zip_path


def load_places(conn: psycopg.Connection, countries: list[str]) -> set[int]:
    """Load populated places from GeoNames country files."""
    place_ids: set[int] = set()

    for cc in countries:
        zip_path = download_country_file(cc)
        with zipfile.ZipFile(zip_path) as zf:
            with zf.open(f"{cc}.txt") as f:
                reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8"), delimiter="\t")
                batch: list[tuple] = []
                for row in reader:
                    if len(row) < 9:
                        continue
                    geoname_id = int(row[0])
                    name = row[1]
                    feature_class = row[6] if len(row) > 6 else None
                    feature_code = row[7] if len(row) > 7 else None
                    lat = float(row[4]) if row[4] else None
                    lon = float(row[5]) if row[5] else None
                    country = row[8] if len(row) > 8 else cc

                    # Only populated places
                    if feature_class != "P":
                        continue

                    place_ids.add(geoname_id)
                    batch.append((geoname_id, name, country, feature_class, feature_code, lat, lon))

                    if len(batch) >= 5000:
                        _upsert_places(conn, batch)
                        batch.clear()

                if batch:
                    _upsert_places(conn, batch)

        print(f"  {cc}: loaded places, total so far: {len(place_ids)}")

    return place_ids


def _upsert_places(conn: psycopg.Connection, batch: list[tuple]) -> None:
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


def load_alternate_names(conn: psycopg.Connection, place_ids: set[int]) -> int:
    """Load alternate names for known place IDs."""
    zip_path = download_alternate_names()
    count = 0

    with zipfile.ZipFile(zip_path) as zf:
        with zf.open("alternateNamesV2.txt") as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8"), delimiter="\t")
            batch: list[tuple] = []
            for row in reader:
                if len(row) < 4:
                    continue
                geoname_id = int(row[1])
                if geoname_id not in place_ids:
                    continue

                lang = row[2] if len(row) > 2 else None
                alias = row[3]
                is_preferred = row[4] == "1" if len(row) > 4 else False
                # row[5] = isShortName, row[6] = isColloquial, row[7] = isHistoric
                is_colloquial = row[6] == "1" if len(row) > 6 else False
                is_historic = row[7] == "1" if len(row) > 7 else False

                # Skip IATA/ICAO codes, postal codes, links
                if lang in ("iata", "icao", "post", "link", "faac", "wkdt", "unlc"):
                    continue

                batch.append((geoname_id, alias, lang, is_preferred, is_colloquial, is_historic))
                count += 1

                if len(batch) >= 5000:
                    _insert_aliases(conn, batch)
                    batch.clear()

            if batch:
                _insert_aliases(conn, batch)

    print(f"  Loaded {count} alternate names")
    return count


def _insert_aliases(conn: psycopg.Connection, batch: list[tuple]) -> None:
    with conn.cursor() as cur:
        # Delete existing aliases for these place_ids, then re-insert
        place_ids = list({row[0] for row in batch})
        cur.execute(
            "DELETE FROM mdm.semantic_place_alias WHERE place_id = ANY(%s)",
            (place_ids,),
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

    db_url = args.database_url or load_database_dsn().to_url()

    countries = [c.strip().upper() for c in args.countries.split(",")]
    print(f"Importing GeoNames aliases for: {', '.join(countries)}")

    with psycopg.connect(db_url) as conn:
        place_ids = load_places(conn, countries)
        load_alternate_names(conn, place_ids)

    print("Done.")


if __name__ == "__main__":
    main()
