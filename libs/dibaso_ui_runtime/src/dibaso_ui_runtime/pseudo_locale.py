"""The ``en-XA`` QA pseudo-locale, derived deterministically from English: accented letters expose hardcoded strings, ~40% padding exposes truncation, ``{placeholders}`` stay verbatim."""

import re

PSEUDO_LOCALE = "en-XA"

_ACCENTS = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "àƀçđéƒĝĥîĵķļḿñôþǫŗšŧûṽŵẋýžÅßÇÐÉƑĜĤÎĴĶĻḾÑÔÞǪŖŠŦÛṼŴẊÝŽ",
)


def is_pseudo_locale(locale: str) -> bool:
    return locale.replace("_", "-").lower() == PSEUDO_LOCALE.lower()


def _pseudo_value(value: str) -> str:
    body = "".join(
        part if i % 2 else part.translate(_ACCENTS)
        for i, part in enumerate(re.split(r"(\{[^}]*\})", value))
    )
    return f"[{body}\u2003{'\u2022' * max(1, len(body) * 4 // 10)}]"


def pseudo_localize(base_catalog: dict[str, str]) -> dict[str, str]:
    return {key: _pseudo_value(value) for key, value in base_catalog.items()}
