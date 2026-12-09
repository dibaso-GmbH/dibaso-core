"""Phonetic encoders (Soundex, Metaphone, Cologne) backed by Rust, with Python fallbacks as the parity oracle.

Cologne has no Python fallback here; it lives in dibaso_examples to keep the dependency direction.
"""

import unicodedata

try:
    import dibaso_rust  # type: ignore[import-not-found]

    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False


def soundex(value: str) -> str:
    if _RUST:
        return dibaso_rust.encode_soundex(value or "")
    return _py_soundex(value or "")


def metaphone(value: str) -> str:
    if _RUST:
        return dibaso_rust.encode_metaphone(value or "")
    return _py_metaphone(value or "")


def cologne(value: str) -> str:
    if _RUST:
        return dibaso_rust.encode_cologne(value or "")
    raise RuntimeError("Rust binding required for cologne fallback path")


def batch_encode(values: list[str], algo: str = "soundex") -> list[str]:
    """Encode many strings in one Rust call, which releases the GIL."""
    if _RUST:
        return dibaso_rust.batch_encode_phonetic(list(values), algo)
    if algo == "soundex":
        return [soundex(v) for v in values]
    if algo == "metaphone":
        return [metaphone(v) for v in values]
    if algo == "cologne":
        return [cologne(v) for v in values]
    raise ValueError(f"unknown algo: {algo}")


_SOUNDEX_MAP = {
    letter: digit
    for digit, letters in {
        "1": "BFPV",
        "2": "CGJKQSXZ",
        "3": "DT",
        "4": "L",
        "5": "MN",
        "6": "R",
    }.items()
    for letter in letters
}


def _letters(value: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", value.upper()) if c.isascii() and c.isalpha()
    )


def _py_soundex(value: str) -> str:
    s = _letters(value)
    if not s:
        return ""
    first = s[0]
    out = [first]
    last = _SOUNDEX_MAP.get(first, "0")
    for ch in s[1:]:
        if ch in "HW":
            continue
        code = _SOUNDEX_MAP.get(ch, "0")
        if code != "0" and code != last:
            out.append(code)
            if len(out) == 4:
                break
        last = code
    return ("".join(out) + "000")[:4]


def _py_metaphone(value: str) -> str:
    s = _letters(value)
    padded = f" {s}  "
    out, i = "", 0
    if s[:2] in ("AE", "GN", "KN", "PN", "WR"):
        i = 1
    elif s[:1] == "X":
        out, i = "S", 1
    elif s[:2] == "WH":
        out, i = "W", 2
    while i < len(s):
        c, prev, nxt, after = s[i], padded[i], padded[i + 2], padded[i + 3]
        skip = 0
        if c in "AEIOU":
            code = c if i == 0 else ""
        elif c == "B" and i == len(s) - 1 and prev == "M":
            code = ""
        elif c == "C" and nxt == "I" and after == "A":
            code = "X"
        elif c in "CS" and nxt == "H":
            code, skip = "X", 1
        elif c == "C" and nxt in "IEY":
            code = "S"
        elif c in "CQ":
            code = "K"
        elif c == "D" and nxt == "G" and after in "EIY":
            code, skip = "J", 1
        elif c == "D":
            code = "T"
        elif c == "G" and nxt == "H":
            code, skip = "" if after in "AEIOU" else "F", 1
        elif c == "G" and nxt == "N":
            code = ""
        elif c == "G":
            code = "J" if nxt in "IEY" else "K"
        elif c == "H":
            voiced = nxt != " " and (nxt in "AEIOU" or (i > 0 and prev not in "AEIOU"))
            code = "H" if voiced else ""
        elif c == "K" and prev == "C":
            code = ""
        elif c == "P" and nxt == "H":
            code, skip = "F", 1
        elif c in "ST" and nxt == "I" and after in "OA":
            code = "X"
        elif c == "T" and nxt == "H":
            code, skip = "0", 1
        elif c in "VZ":
            code = "F" if c == "V" else "S"
        elif c in "WY" and nxt not in "AEIOU":
            code = ""
        elif c == "X":
            out += "" if out.endswith("K") else "K"
            code = "S"
        else:
            code = c
        if code and not out.endswith(code):
            out += code
        i += 1 + skip
    return out
