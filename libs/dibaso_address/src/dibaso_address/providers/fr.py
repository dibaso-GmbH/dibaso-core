"""France: Base Adresse Nationale (CSV, gzip, daily; national file or one per département).

Rows are ``;``-separated UTF-8. ``id`` is the interoperability key ``<commune>_<street>_<number>``;
its first two parts are the street id (``id_fantoir`` is missing on some rows). The number
suffix ``rep`` is written both long and short ("bis" / "b"), so both forms are accepted. The
sample is a plain CSV.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator
from pathlib import Path

from dibaso_address.files import members
from dibaso_address.model import RefAddress
from dibaso_address.street import canonical, house_number

SAMPLE = "fr.csv"
_SHORT = {"BIS": "B", "TER": "T", "QUATER": "Q"}
_LONG = {short: long for long, short in _SHORT.items()}


def open_url() -> str:
    return "https://adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-france.csv.gz"


def licence(path: Path) -> str:
    return "Base Adresse Nationale, Licence Ouverte / Open Licence 2.0"


def parse(path: Path) -> Iterator[RefAddress]:
    for stream in members(path):
        for row in csv.DictReader(
            io.TextIOWrapper(stream, encoding="utf-8", errors="replace"), delimiter=";"
        ):
            rep = canonical(row["rep"])
            short = _SHORT.get(rep, rep)
            suffixes = dict.fromkeys((rep, short, _LONG.get(short, short)))
            yield RefAddress(
                ref_address_id=row["id"],
                ref_street_id="_".join(row["id"].split("_")[:2]),
                street_names=(row["nom_voie"],),
                house_numbers=tuple(house_number(row["numero"] + s) for s in suffixes),
                postcode=row["code_postal"],
                locality=row["nom_commune"],
                municipality_code=row["code_insee"],
                status="real",
            )
