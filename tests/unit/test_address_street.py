from __future__ import annotations

import pytest
from dibaso_address.street import split_street_line, street_key


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Rhonestrasse 14", ("Rhonestrasse", "14")),
        ("Rue du Rhône 14", ("Rue du Rhône", "14")),
        ("14 rue du Rhône", ("rue du Rhône", "14")),
        ("Bahnhofstr. 1a", ("Bahnhofstr.", "1A")),
        ("Hauptstrasse 12 b", ("Hauptstrasse", "12B")),
        ("Klybeckstrasse 1.1", ("Klybeckstrasse", "1.1")),
        ("Klybeckstrasse 11", ("Klybeckstrasse", "11")),
        ("Via San Martino", ("Via San Martino", "")),
        ("Strasse des 17. Juni 3", ("Strasse des 17. Juni", "3")),
    ],
)
def test_split_street_line(line, expected):
    assert split_street_line(line) == expected


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Rhonestrasse", "Rue du Rhône"),
        ("Lausannerstrasse", "Rue de Lausanne"),
        ("Bahnhofstr.", "Bahnhofstraße"),
        ("Bahnhof Strasse", "Bahnhofstrasse"),
        ("Bernerstrasse", "Rue de Berne"),
        ("Rheinquai", "Rheinkai"),
    ],
)
def test_equivalent_names_share_a_key(a, b):
    assert street_key(a) == street_key(b)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Avenue de Lausanne", "Rue de Lausanne"),
        ("Rhoneweg", "Rue du Rhône"),
        ("Bahnhofplatz", "Bahnhofstrasse"),
    ],
)
def test_different_street_types_stay_apart(a, b):
    assert street_key(a) != street_key(b)


@pytest.mark.parametrize(
    ("name", "key"),
    [("Rue du Rhône", "STREET:RHONE"), ("Rue du Chemin-de-Fer", "STREET:CHEMIN FER")],
)
def test_key_shape(name, key):
    assert street_key(name) == key
