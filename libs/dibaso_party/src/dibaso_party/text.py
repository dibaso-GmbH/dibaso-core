"""Name text keys: accents stripped, canonical upper-case tokens and the Cologne phonetic code."""

import hashlib
import re
import unicodedata

_COLOGNE_CODES = {
    ch: code
    for chars, code in (
        ("AEIOUJY", 0),
        ("BP", 1),
        ("FVW", 3),
        ("GKQ", 4),
        ("L", 5),
        ("MN", 6),
        ("R", 7),
        ("SZ", 8),
    )
    for ch in chars
}


def strip_accents(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c))


def canonical_token(value: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", strip_accents(value).upper()).strip()


def cologne_phonetic(name: str) -> str:
    """Cologne phonetic (Koelner Phonetik) code of a name."""
    chars = "".join(c for c in strip_accents(name).upper() if c.isascii() and c.isalpha())
    if not chars:
        return ""
    padded = f" {chars} "
    codes: list[int] = []
    for i, ch in enumerate(chars):
        prev_ch, next_ch = padded[i], padded[i + 2]
        if ch in _COLOGNE_CODES:
            codes.append(_COLOGNE_CODES[ch])
        elif ch in "DT":
            codes.append(8 if next_ch in ("C", "S", "Z") else 2)
        elif ch == "C":
            if i == 0:
                codes.append(4 if next_ch in "AHKLOQRUX" else 8)
            elif prev_ch in "SZ":
                codes.append(8)
            else:
                codes.append(4 if next_ch in "AHKOQUX" else 8)
        elif ch == "X":
            codes.append(48 if prev_ch not in ("C", "K", "Q") else 8)
        else:
            codes.append(255)
    result: list[str] = []
    prev_code = 255
    for i, code in enumerate(codes):
        if code == 255:
            continue
        if code == 48:
            if prev_code != 4:
                result.append("4")
            if prev_code != 8:
                result.append("8")
            prev_code = 8
            continue
        if code == prev_code:
            continue
        if code == 0 and i > 0:
            prev_code = code
            continue
        result.append(str(code))
        prev_code = code
    return "".join(result) if result else "0"


_UMLAUTS = str.maketrans({"ß": "ss", "ẞ": "SS"})
_DROPPED = re.compile(
    r"\b(?:GESELLSCHAFT MIT BESCHRANKTER HAFTUNG|AKTIENGESELLSCHAFT|AB|AG|AND|BV|CO|EK|ET|EV|GBR"
    r"|GES|GMBH|HAFTUNGSBESCHRANKT|INC|KG|KGAA|LIMITED|LLC|LTD|MBH|OHG|PLC|SA|SAGL|SARL|SAS|SE|SPA"
    r"|UG|UND)\b"
)
_SINGLE_LETTERS = re.compile(r"\b([A-Z]) (?=[A-Z]\b)")
_GERMAN_VOWELS = re.compile(r"(A|O|U)E")


def organization_key(name: str) -> str:
    """Legal name without legal form, joiners and punctuation, German vowel spellings folded: 'Müller & Söhne GmbH & Co. KG' -> 'MULLER SOHNE'."""
    text = _SINGLE_LETTERS.sub(r"\1", canonical_token(name.translate(_UMLAUTS)))
    return " ".join(_DROPPED.sub(" ", _GERMAN_VOWELS.sub(r"\1", text)).split())


def vat_key(vat_id: str | None) -> str:
    """VAT ID as upper-case letters and digits only: 'de 123 456 789' -> 'DE123456789'."""
    return re.sub(r"[^A-Z0-9]", "", (vat_id or "").upper())


def address_hash(country: str, postcode: str, city: str, street_line: str) -> str:
    """The contact normalizer's address hash over already normalized address parts."""
    return hashlib.sha256(f"{country}|{postcode}|{city}|{street_line}".encode()).hexdigest()
