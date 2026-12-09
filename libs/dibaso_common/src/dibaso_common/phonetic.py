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


def _py_soundex(value: str) -> str:
    folded = unicodedata.normalize("NFKD", value.upper())
    s = "".join(c for c in folded if c.isascii() and c.isalpha())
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
    return "".join(c for c in value.upper() if c.isalpha() and c not in "AEIOU")[:4]
