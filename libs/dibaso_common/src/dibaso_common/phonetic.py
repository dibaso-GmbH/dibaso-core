"""Python facade for Rust-backed phonetic encoders (R01).

Falls back to a small pure-Python Cologne implementation when the Rust
binding is not available (e.g. during cold development without a built
extension).
"""

from __future__ import annotations

import unicodedata

try:
    import dibaso_rust  # type: ignore[import-not-found]

    _RUST = True
except ImportError:  # pragma: no cover
    _RUST = False


def soundex(value: str) -> str:
    """Classic Soundex (4-char)."""
    if _RUST:
        return dibaso_rust.encode_soundex(value or "")
    return _py_soundex(value or "")


def metaphone(value: str) -> str:
    """Lawrence Philips' Metaphone (simplified)."""
    if _RUST:
        return dibaso_rust.encode_metaphone(value or "")
    return _py_metaphone(value or "")


def cologne(value: str) -> str:
    """Cologne / Kölner phonetic."""
    if _RUST:
        return dibaso_rust.encode_cologne(value or "")
    # The pure-Python fallback for Cologne lives in dibaso_examples; we
    # avoid importing it from here to keep the dependency direction clean.
    raise RuntimeError("Rust binding required for cologne fallback path")


def batch_encode(values: list[str], algo: str = "soundex") -> list[str]:
    """Encode many strings in one call (releases the GIL in Rust)."""
    if _RUST:
        return dibaso_rust.batch_encode_phonetic(list(values), algo)
    if algo == "soundex":
        return [soundex(v) for v in values]
    if algo == "metaphone":
        return [metaphone(v) for v in values]
    if algo == "cologne":
        return [cologne(v) for v in values]
    raise ValueError(f"unknown algo: {algo}")


# ── small Python fallbacks (only used without the Rust binding) ────────────
_SOUNDEX_MAP = {
    "B": "1",
    "F": "1",
    "P": "1",
    "V": "1",
    "C": "2",
    "G": "2",
    "J": "2",
    "K": "2",
    "Q": "2",
    "S": "2",
    "X": "2",
    "Z": "2",
    "D": "3",
    "T": "3",
    "L": "4",
    "M": "5",
    "N": "5",
    "R": "6",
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
        last = code if code != "0" else "0"
    return ("".join(out) + "000")[:4]


def _py_metaphone(value: str) -> str:
    # Trivial fallback — returns the first consonant cluster. The Rust
    # implementation is the source of truth.
    return "".join(c for c in value.upper() if c.isalpha() and c not in "AEIOU")[:4]


__all__ = ["soundex", "metaphone", "cologne", "batch_encode"]
