"""Name text keys: accents stripped, canonical upper-case tokens and the Cologne phonetic code."""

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
