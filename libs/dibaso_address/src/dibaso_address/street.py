"""Street-line parsing and the language-neutral street key.

``split_street_line("Rhonestrasse 14")`` returns ``("Rhonestrasse", "14")``; the number may also
lead ("14 rue du Rhône"). ``street_key`` maps names that differ only by language or spelling of the
street type to one key: "Rhonestrasse" and "Rue du Rhône" both give ``STREET:RHONE``,
"Lausannerstrasse" and "Rue de Lausanne" both ``STREET:LAUSANNE``, while "Avenue de Lausanne"
gives ``AVENUE:LAUSANNE``. The key only selects among official names of one postcode; it is never
an identity by itself.
"""

from __future__ import annotations

import re
import unicodedata

TYPE_CLASSES = {
    "STRASSE": "STREET",
    "STR": "STREET",
    "RUE": "STREET",
    "VIA": "STREET",
    "GASSE": "LANE",
    "RUELLE": "LANE",
    "VICOLO": "LANE",
    "WEG": "PATH",
    "CHEMIN": "PATH",
    "SENTIERO": "PATH",
    "PLATZ": "SQUARE",
    "PLACE": "SQUARE",
    "PIAZZA": "SQUARE",
    "ALLEE": "AVENUE",
    "AVENUE": "AVENUE",
    "VIALE": "AVENUE",
    "QUAI": "QUAY",
    "KAI": "QUAY",
    "NABREZI": "QUAY",
    "NABR": "QUAY",
    "PL": "SQUARE",
    "NAMESTI": "SQUARE",
    "NAM": "SQUARE",
    "AV": "AVENUE",
    "AVE": "AVENUE",
    "CHE": "PATH",
    "BOULEVARD": "BOULEVARD",
    "BD": "BOULEVARD",
    "IMPASSE": "IMPASSE",
    "IMP": "IMPASSE",
    "ROUTE": "ROUTE",
    "RTE": "ROUTE",
    "COURS": "COURS",
    "CRS": "COURS",
    "FAUBOURG": "FAUBOURG",
    "FBG": "FAUBOURG",
    "TRIDA": "TRIDA",
    "TR": "TRIDA",
}
COMPOUND_SUFFIXES = ("STRASSE", "GASSE", "PLATZ", "ALLEE", "QUAI", "WEG", "STR", "KAI")
ARTICLES = {"DE", "DU", "DES", "LA", "LE", "L", "D", "DEL", "DELLA", "DI"}

_NUMBER = (
    r"(?:(?:č\.?\s?)?ev\.?\s?(?:č\.?\s?)?)?\d+\s?(?:bis|ter|quater|[a-z])?(?:[-/.]\d+\s?[a-z]?)?"
)
_NUMBER_LAST = re.compile(rf"^(?P<street>.*?\D)[\s,]+(?P<number>{_NUMBER})$", re.IGNORECASE)
_NUMBER_FIRST = re.compile(rf"^(?P<number>{_NUMBER})[\s,]+(?P<street>.+)$", re.IGNORECASE)


def canonical(value: str) -> str:
    ascii_text = "".join(
        c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c)
    )
    return " ".join(re.sub(r"[^A-Z0-9]+", " ", ascii_text.upper()).split())


def house_number(value: str) -> str:
    text = re.sub(r"^(?:C )?EV (?:C )?", "EV", canonical(value))
    return re.sub(r"(?<=\d) (?=\d)", ".", text).replace(" ", "")


def split_street_line(line: str) -> tuple[str, str]:
    text = line.strip()
    match = _NUMBER_LAST.match(text) or _NUMBER_FIRST.match(text)
    if match is None:
        return text, ""
    return match["street"].strip(" ,"), house_number(match["number"])


def street_key(name: str) -> str:
    street_class = ""
    core: list[str] = []
    for token in canonical(name).split():
        if token in TYPE_CLASSES and not street_class:
            street_class = TYPE_CLASSES[token]
            continue
        if token in ARTICLES:
            continue
        for suffix in COMPOUND_SUFFIXES:
            if token.endswith(suffix) and len(token) > len(suffix) + 1:
                street_class = street_class or TYPE_CLASSES[suffix]
                token = token[: -len(suffix)]
                break
        core.append(token[:-1] if token.endswith("ER") and len(token) > 4 else token)
    return f"{street_class}:{' '.join(core)}"
