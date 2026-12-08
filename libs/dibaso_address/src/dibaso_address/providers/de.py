"""Germany: Deutsche Post Direkt DATAFACTORY BUILDINGS (licensed, quarterly; no open source).

Assumed layout until the record description arrives with the licence (plan 192 P4b): ``;``-separated
UTF-8 text with the header ``GEBAEUDE_ID;PLZ;ORT;ORTSTEIL;STRASSE;HAUSNUMMER;HAUSNUMMERNZUSATZ;AGS``,
one row per address. A building may carry several addresses, so the address id is the building id
plus the house number; the street id is the municipality key (or the postcode) plus the street name.
The sample is a synthetic mock in this layout.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator
from pathlib import Path

from dibaso_common.errors import AppError

from dibaso_address.files import members
from dibaso_address.model import RefAddress
from dibaso_address.street import canonical, house_number

SAMPLE = "de.txt"


def open_url() -> str:
    raise AppError("REFERENCE_ADDRESS_NO_OPEN_SOURCE", meta={"country": "DE"})


def licence(path: Path) -> str:
    return "Deutsche Post Direkt DATAFACTORY BUILDINGS, licensed for internal use"


def parse(path: Path) -> Iterator[RefAddress]:
    for stream in members(path):
        for row in csv.DictReader(
            io.TextIOWrapper(stream, encoding="utf-8-sig", errors="replace"), delimiter=";"
        ):
            number = house_number(row["HAUSNUMMER"] + row["HAUSNUMMERNZUSATZ"])
            yield RefAddress(
                ref_address_id=f"{row['GEBAEUDE_ID']}:{number}",
                ref_street_id=f"{row['AGS'] or row['PLZ']}:{canonical(row['STRASSE'])}",
                street_names=(row["STRASSE"],),
                house_numbers=(number,),
                postcode=row["PLZ"],
                locality=row["ORT"],
                municipality_code=row["AGS"],
                status="real",
            )
