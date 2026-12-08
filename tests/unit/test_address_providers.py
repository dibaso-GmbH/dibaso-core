from __future__ import annotations

import pytest
from dibaso_address.providers import PROVIDERS
from dibaso_address.sources import SAMPLES


def _sample(country: str) -> dict:
    provider = PROVIDERS[country]
    return {r.ref_address_id: r for r in provider.parse(SAMPLES / provider.SAMPLE)}


@pytest.mark.parametrize(
    ("country", "count", "ref_address_id", "street_names", "house_numbers", "postcode", "locality"),
    [
        ("CH", 13, "101456133", ("Rue du Rhône",), ("14",), "1204", "Genève"),
        (
            "CH",
            13,
            "101744130",
            ("Bahnhofstrasse", "Rue de la Gare"),
            ("10",),
            "2502",
            "Biel/Bienne",
        ),
        ("AT", 6, "6809576", ("Mariahilfer Straße",), ("1A",), "1060", "Wien"),
        ("CZ", 6, "23238364", ("Gagarinova",), ("3.4", "4"), "77900", "Olomouc"),
        ("CZ", 6, "1358049", ("Lhota",), ("34",), "27301", "Lhota"),
        ("CZ", 6, "11103469", ("Lhota",), ("EV2",), "75131", "Lhota"),
        ("DE", 8, "MOCK0005:12A", ("Hauptstraße",), ("12A",), "79539", "Lörrach"),
        (
            "FR",
            8,
            "75102_7930_00010_b",
            ("Rue du Quatre Septembre",),
            ("10B", "10BIS"),
            "75002",
            "Paris 2e Arrondissement",
        ),
    ],
)
def test_parse_sample(
    country, count, ref_address_id, street_names, house_numbers, postcode, locality
):
    rows = _sample(country)
    row = rows[ref_address_id]
    assert len(rows) == count
    assert (row.street_names, row.house_numbers, row.postcode, row.locality) == (
        street_names,
        house_numbers,
        postcode,
        locality,
    )


def test_street_ids_keep_code_spaces_apart():
    rows = _sample("CZ")
    assert (rows["23238364"].ref_street_id, rows["1358049"].ref_street_id) == ("U327930", "C80926")


def test_de_assumed_layout_is_pinned():
    header = (SAMPLES / PROVIDERS["DE"].SAMPLE).read_text(encoding="utf-8").splitlines()[0]
    assert header == "GEBAEUDE_ID;PLZ;ORT;ORTSTEIL;STRASSE;HAUSNUMMER;HAUSNUMMERNZUSATZ;AGS"


def test_de_building_keeps_its_addresses_apart():
    rows = _sample("DE")
    assert (rows["MOCK0004:12"].ref_street_id, rows["MOCK0004:1"].ref_street_id) == (
        "08336050:HAUPTSTRASSE",
        "08336050:BASLER STRASSE",
    )


def test_licence_carries_record_date():
    provider = PROVIDERS["AT"]
    assert "Stichtagsdaten vom 01.10.2026" in provider.licence(SAMPLES / provider.SAMPLE)
