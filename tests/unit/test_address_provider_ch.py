from __future__ import annotations

from pathlib import Path

import dibaso_address
from dibaso_address.providers import ch

SAMPLE = Path(dibaso_address.__file__).parent / "samples" / "ch.csv"


def test_parse_sample():
    rows = {r.ref_address_id: r for r in ch.parse(SAMPLE)}
    assert len(rows) == 13
    rhone = rows["101456133"]
    assert (rhone.ref_street_id, rhone.street_names, rhone.house_number, rhone.postcode) == (
        "10115978",
        ("Rue du Rhône",),
        "14",
        "1204",
    )
    assert rows["101744130"].street_names == ("Bahnhofstrasse", "Rue de la Gare")
