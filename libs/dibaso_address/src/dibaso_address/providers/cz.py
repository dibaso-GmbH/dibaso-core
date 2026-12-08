"""Czech Republic: ČÚZK RÚIAN address points (CSV per municipality in a zip, monthly).

Rows are ``;``-separated cp1250. Addresses without a street name use the name of the part of the
municipality; their street id is the part code with prefix ``C`` (street codes get ``U``). House
numbers follow the postal convention: with an orientation number the forms are
``"<č.p.>/<č.o.>"`` and ``"<č.o.>"``, otherwise ``"<č.p.>"``; evidence numbers (č.ev.) carry the
prefix ``EV``. The sample is a directory with one such CSV.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path

from dibaso_address.files import members
from dibaso_address.model import RefAddress
from dibaso_address.street import house_number

SAMPLE = "cz"


def open_url() -> str:
    month_end = date.today().replace(day=1) - timedelta(days=1)
    return f"https://vdp.cuzk.cz/vymenny_format/csv/{month_end:%Y%m%d}_OB_ADR_csv.zip"


def licence(path: Path) -> str:
    return "© ČÚZK, RÚIAN (CC BY 4.0)"


def parse(path: Path) -> Iterator[RefAddress]:
    for stream in members(path):
        for row in csv.DictReader(
            io.TextIOWrapper(stream, encoding="cp1250", errors="replace"), delimiter=";"
        ):
            building = ("EV" if row["Typ SO"] == "č.ev." else "") + row["Číslo domovní"]
            orientation = row["Číslo orientační"] + row["Znak čísla orientačního"]
            forms = (f"{building}/{orientation}", orientation) if orientation else (building,)
            street = row["Název ulice"]
            yield RefAddress(
                ref_address_id=row["Kód ADM"],
                ref_street_id=f"U{row['Kód ulice']}" if street else f"C{row['Kód části obce']}",
                street_names=(street or row["Název části obce"],),
                house_numbers=tuple(house_number(f) for f in forms),
                postcode=row["PSČ"],
                locality=row["Název obce"],
                municipality_code=row["Kód obce"],
                status="real",
            )
