"""Switzerland: swisstopo "Amtliches Verzeichnis der Gebäudeadressen" (CSV, LV95, daily).

Rows are ``;``-separated UTF-8 with a BOM; quoted fields may contain ``;``. ``STN_LABEL`` holds
every official name of a street joined by `` / ``; ``ZIP_LABEL`` is ``"<PLZ> <Ort>"``. The open
download is a zip with one CSV; the sample is the CSV itself.
"""

from __future__ import annotations

import csv
import io
import zipfile
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path

from dibaso_address.model import RefAddress
from dibaso_address.street import house_number

OPEN_URL = (
    "https://data.geo.admin.ch/ch.swisstopo.amtliches-gebaeudeadressverzeichnis/"
    "amtliches-gebaeudeadressverzeichnis_ch/amtliches-gebaeudeadressverzeichnis_ch_2056.csv.zip"
)
LICENCE = "swisstopo free geodata terms of use; source: © swisstopo"


def parse(path: Path) -> Iterator[RefAddress]:
    with ExitStack() as stack:
        if zipfile.is_zipfile(path):
            archive = stack.enter_context(zipfile.ZipFile(path))
            raw = stack.enter_context(archive.open(archive.namelist()[0]))
        else:
            raw = stack.enter_context(path.open("rb"))
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig"), delimiter=";"):
            postcode, locality = row["ZIP_LABEL"].split(" ", 1)
            yield RefAddress(
                ref_address_id=row["ADR_EGAID"],
                ref_street_id=row["STR_ESID"],
                street_names=tuple(n.strip() for n in row["STN_LABEL"].split(" / ")),
                house_number=house_number(row["ADR_NUMBER"]),
                postcode=postcode,
                locality=locality,
                municipality_code=row["COM_FOSNR"],
                status=row["ADR_STATUS"],
            )
