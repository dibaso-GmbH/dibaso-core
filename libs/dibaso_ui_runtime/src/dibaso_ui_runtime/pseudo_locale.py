"""Pseudo-localization for QA (plan 165 F0 / 152 P9).

The ``en-XA`` pseudo-locale is derived deterministically from the English
base catalog. It expands and accents each translatable run so that QA can
spot, at a glance:

  * **hardcoded strings** — anything still in plain ASCII English did not pass
    through the catalog;
  * **truncation / layout overflow** — pseudo text is ~40% longer and wrapped
    in brackets, surfacing fixed-width containers;
  * **concatenation bugs** — ``{placeholders}`` are preserved verbatim so a
    broken interpolation is obvious.

This is a pure, side-effect-free transform: same input always yields the same
output, so bundle ETags stay stable.
"""

from __future__ import annotations

PSEUDO_LOCALE = "en-XA"

# Accent map applied per ASCII letter. Placeholders, digits, and punctuation
# are left untouched so interpolation and formatting remain verifiable.
_ACCENTS = {
    "a": "\u00e0",
    "b": "\u0180",
    "c": "\u00e7",
    "d": "\u0111",
    "e": "\u00e9",
    "f": "\u0192",
    "g": "\u011d",
    "h": "\u0125",
    "i": "\u00ee",
    "j": "\u0135",
    "k": "\u0137",
    "l": "\u013c",
    "m": "\u1e3f",
    "n": "\u00f1",
    "o": "\u00f4",
    "p": "\u00fe",
    "q": "\u01eb",
    "r": "\u0157",
    "s": "\u0161",
    "t": "\u0167",
    "u": "\u00fb",
    "v": "\u1e7d",
    "w": "\u0175",
    "x": "\u1e8b",
    "y": "\u00fd",
    "z": "\u017e",
    "A": "\u00c5",
    "B": "\u00df",
    "C": "\u00c7",
    "D": "\u00d0",
    "E": "\u00c9",
    "F": "\u0191",
    "G": "\u011c",
    "H": "\u0124",
    "I": "\u00ce",
    "J": "\u0134",
    "K": "\u0136",
    "L": "\u013b",
    "M": "\u1e3e",
    "N": "\u00d1",
    "O": "\u00d4",
    "P": "\u00de",
    "Q": "\u01ea",
    "R": "\u0156",
    "S": "\u0160",
    "T": "\u0166",
    "U": "\u00db",
    "V": "\u1e7c",
    "W": "\u0174",
    "X": "\u1e8a",
    "Y": "\u00dd",
    "Z": "\u017d",
}


def is_pseudo_locale(locale: str) -> bool:
    """True when ``locale`` requests the QA pseudo-locale (case-insensitive)."""
    return locale.replace("_", "-").lower() == PSEUDO_LOCALE.lower()


def _pseudo_value(value: str) -> str:
    out: list[str] = []
    i = 0
    n = len(value)
    while i < n:
        ch = value[i]
        # Preserve {placeholder} runs verbatim.
        if ch == "{":
            end = value.find("}", i)
            if end != -1:
                out.append(value[i : end + 1])
                i = end + 1
                continue
        out.append(_ACCENTS.get(ch, ch))
        i += 1
    body = "".join(out)
    # ~40% expansion via repeated padding glyphs, plus visible delimiters.
    pad_len = max(1, len(body) * 4 // 10)
    pad = ("\u2022" * pad_len)[:pad_len]
    return f"[{body}\u2003{pad}]"


def pseudo_localize(base_catalog: dict[str, str]) -> dict[str, str]:
    """Return a pseudo-localized copy of ``base_catalog`` (English values)."""
    return {key: _pseudo_value(value) for key, value in base_catalog.items()}
