"""Austria: BEV "Adresse Relationale Tabellen - Stichtagsdaten" (CSV tables in a zip, half-yearly).

``ADRESSE.csv`` holds the addresses (``ADRCD``), ``STRASSE.csv`` the streets (``SKZ``) with the
postal locality ``ZUSTELLORT``; both are ``;``-separated UTF-8 with a BOM. A name suffix with
``SZUSADRBEST = 1`` is part of the official name. The attribution must carry the record date
from ``Aktualitaetsstand.txt``. The sample is a directory with the same files.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterator
from pathlib import Path

from dibaso_address.files import member
from dibaso_address.model import RefAddress
from dibaso_address.street import house_number

SAMPLE = "at"


def open_url() -> str:
    return "https://data.bev.gv.at/download/Adressregister/Adresse_Relationale_Tabellen_Stichtagsdaten.zip"


def licence(path: Path) -> str:
    with member(path, "Aktualitaetsstand.txt") as stream:
        record_date = re.search(r"\d{2}\.\d{2}\.\d{4}", stream.read().decode("cp1252"))[0]
    return f"© Österreichisches Adressregister, Stichtagsdaten vom {record_date} (CC BY 4.0)"


def _rows(path: Path, name: str) -> Iterator[dict[str, str]]:
    with member(path, name) as stream:
        yield from csv.DictReader(
            io.TextIOWrapper(stream, encoding="utf-8-sig", errors="replace"), delimiter=";"
        )


def parse(path: Path) -> Iterator[RefAddress]:
    streets = {row["SKZ"]: row for row in _rows(path, "STRASSE.csv")}
    for row in _rows(path, "ADRESSE.csv"):
        street = streets[row["SKZ"]]
        name = street["STRASSENNAME"]
        suffixed = (
            (f"{name} {street['STRASSENNAMENZUSATZ']}",) if street["SZUSADRBEST"] == "1" else ()
        )
        yield RefAddress(
            ref_address_id=row["ADRCD"],
            ref_street_id=row["SKZ"],
            street_names=(name, *suffixed),
            house_numbers=(house_number(row["HNR_ADR_ZUSAMMEN"]),),
            postcode=row["PLZ"],
            locality=street["ZUSTELLORT"],
            municipality_code=row["GKZ"],
            status="real",
        )
