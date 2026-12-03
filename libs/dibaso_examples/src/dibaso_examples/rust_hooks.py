from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from typing import Protocol

from dibaso_common.observability import log_call


@dataclass(frozen=True, slots=True)
class NameToken:
    token: str
    is_initial: bool


@dataclass(frozen=True, slots=True)
class ContactNormalization:
    country_code: str
    postal_code: str
    city: str
    street_line: str
    first_name_key: str
    last_name_key: str
    full_name_key: str
    phonetic_tokens: tuple[str, ...]
    address_hash: str
    backend: str
    # New L1 fields
    surname_norm: str = ""
    given_names_norm: str = ""
    given_name_tokens: tuple[NameToken, ...] = ()
    title: str = ""
    # L3 field
    surname_cologne: str = ""


class ContactNormalizer(Protocol):
    def normalize(
        self,
        *,
        country_code: str,
        street_line: str,
        postal_code: str,
        city: str,
        first_name: str,
        last_name: str,
        place_aliases: dict[str, str] | None = None,
    ) -> ContactNormalization: ...


def _strip_accents(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c))


def _canonical_token(value: str) -> str:
    value = _strip_accents(value).upper().strip()
    value = re.sub(r"[^A-Z0-9]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _cologne_phonetic(name: str) -> str:
    """Compute the Cologne phonetic (Kölner Phonetik) code for a name."""
    chars = [c for c in _strip_accents(name).upper() if c.isalpha()]
    if not chars:
        return ""
    codes: list[int] = []
    for i, ch in enumerate(chars):
        prev_ch = chars[i - 1] if i > 0 else None
        next_ch = chars[i + 1] if i + 1 < len(chars) else None
        if ch in "AEIOUJY":
            codes.append(0)
        elif ch == "H":
            codes.append(255)
        elif ch in "BP":
            codes.append(1)
        elif ch in "FVW":
            codes.append(3)
        elif ch in "GKQ":
            codes.append(4)
        elif ch == "L":
            codes.append(5)
        elif ch in "MN":
            codes.append(6)
        elif ch == "R":
            codes.append(7)
        elif ch in "SZ":
            codes.append(8)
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


class PythonFallbackNormalizer:
    """Pure-Python fallback.

    The public framework intentionally keeps this deterministic and simple.
    In production/private repos, this hook is where libpostal / language-specific
    phonetics / country-specific rules will be plugged in.
    """

    # Title prefixes sorted longest-first for greedy matching.
    _TITLE_PREFIXES: tuple[str, ...] = (
        "PROF. DR. MED.",
        "PROF. DR.",
        "DIPL.-ING.",
        "PROF.",
        "DR. MED.",
        "DR.",
        "MR.",
        "MRS.",
        "MS.",
        "MISS",
        "MR",
        "MRS",
        "MS",
        "HERR",
        "FRAU",
    )

    @staticmethod
    def _strip_title(canonical_name: str) -> tuple[str, str]:
        for prefix in PythonFallbackNormalizer._TITLE_PREFIXES:
            if canonical_name.startswith(prefix):
                rest = canonical_name[len(prefix) :]
                # Must be followed by whitespace or end-of-string (word boundary)
                if not rest or rest[0] == " ":
                    return rest.strip(), prefix.rstrip(".")
            no_dot = prefix.rstrip(".")
            if no_dot and canonical_name.startswith(no_dot):
                rest = canonical_name[len(no_dot) :]
                if not rest or rest[0] in ". ":
                    return rest.lstrip(".").strip(), no_dot
        return canonical_name, ""

    @staticmethod
    def _preprocess_name(given: str, surname: str) -> tuple[tuple[NameToken, ...], str, str]:
        given_expanded = given.replace("-", " ")
        tokens: list[NameToken] = []
        for t in given_expanded.split():
            if not t:
                continue
            is_initial = len(t) == 1 or (len(t) == 2 and t.endswith("."))
            clean = t.rstrip(".")
            tokens.append(NameToken(token=clean, is_initial=is_initial))
        given_names_norm = " ".join(t.token for t in tokens)
        return tuple(tokens), given_names_norm, surname

    def normalize(
        self,
        *,
        country_code: str,
        street_line: str,
        postal_code: str,
        city: str,
        first_name: str,
        last_name: str,
        place_aliases: dict[str, str] | None = None,
    ) -> ContactNormalization:
        country_code = country_code.upper().strip()
        city_key = _canonical_token(city)
        street_key = _canonical_token(street_line)
        postal_key = _canonical_token(postal_code)
        first_canon = _canonical_token(first_name)
        last_canon = _canonical_token(last_name)
        first_key = first_canon.replace(" ", "")
        last_key = last_canon.replace(" ", "")

        # City resolution via place aliases (GeoNames data passed in by caller).
        # Without place_aliases, city passes through as canonical_token output.
        if place_aliases:
            alias_key = f"{city_key}:{country_code}"
            city_key = place_aliases.get(alias_key, city_key)

        # Title stripping
        combined = f"{first_canon} {last_canon}"
        stripped, title = self._strip_title(combined)
        parts = stripped.split()
        if len(parts) > 1:
            given_part = " ".join(parts[:-1])
            surname_part = parts[-1]
        elif len(parts) == 1:
            given_part = ""
            surname_part = parts[0]
        else:
            given_part = ""
            surname_part = ""

        given_name_tokens, given_names_norm, surname_norm = self._preprocess_name(
            given_part, surname_part
        )

        # Cologne phonetic for the surname
        surname_cologne = _cologne_phonetic(surname_norm)

        # No more hardcoded MEYER→MEIER folding — Cologne matching handles it
        full_name_key = f"{first_key}|{last_key}"
        phonetic_tokens = (
            full_name_key,
            f"LN:{last_key}",
            f"FN:{first_key}",
            f"CLN:{surname_cologne}",
        )
        payload = f"{country_code}|{postal_key}|{city_key}|{street_key}"
        addr_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        return ContactNormalization(
            country_code=country_code,
            postal_code=postal_key,
            city=city_key,
            street_line=street_key,
            first_name_key=first_key,
            last_name_key=last_key,
            full_name_key=full_name_key,
            phonetic_tokens=phonetic_tokens,
            address_hash=addr_hash,
            backend="python-fallback",
            surname_norm=surname_norm,
            given_names_norm=given_names_norm,
            given_name_tokens=given_name_tokens,
            title=title,
            surname_cologne=surname_cologne,
        )


class RustBackedNormalizer:
    def __init__(self) -> None:
        import dibaso_rust  # type: ignore

        self._rust = dibaso_rust

    def normalize(
        self,
        *,
        country_code: str,
        street_line: str,
        postal_code: str,
        city: str,
        first_name: str,
        last_name: str,
        place_aliases: dict[str, str] | None = None,
    ) -> ContactNormalization:
        payload = self._rust.normalize_contact(
            country_code=country_code,
            street_line=street_line,
            postal_code=postal_code,
            city=city,
            first_name=first_name,
            last_name=last_name,
            place_aliases=place_aliases,
        )
        given_tokens = tuple(
            NameToken(token=t["token"], is_initial=t["is_initial"])
            for t in payload.get("given_name_tokens", [])
        )
        return ContactNormalization(
            country_code=payload["country_code"],
            postal_code=payload["postal_code"],
            city=payload["city"],
            street_line=payload["street_line"],
            first_name_key=payload["first_name_key"],
            last_name_key=payload["last_name_key"],
            full_name_key=payload["full_name_key"],
            phonetic_tokens=tuple(payload["phonetic_tokens"]),
            address_hash=payload["address_hash"],
            backend=payload.get("backend", "rust"),
            surname_norm=payload.get("surname_norm", ""),
            given_names_norm=payload.get("given_names_norm", ""),
            given_name_tokens=given_tokens,
            title=payload.get("title", ""),
            surname_cologne=payload.get("surname_cologne", ""),
        )


def get_contact_normalizer() -> ContactNormalizer:
    try:
        return RustBackedNormalizer()
    except Exception:
        return PythonFallbackNormalizer()


# ---------------------------------------------------------------------------
# Python PlaceAliasResolver — mirrors Rust HashMapPlaceResolver (L4-T5)
# ---------------------------------------------------------------------------


class PlaceAliasResolverPy:
    """In-memory place alias resolver backed by a dict.

    Loaded from the mdm.semantic_place_alias table at service startup.
    Used to resolve e.g. "Genf" → "GENEVE" or "Hermannstadt" → "SIBIU".
    """

    def __init__(self) -> None:
        self._aliases: dict[tuple[str, str], str] = {}

    def insert(self, alias: str, country_code: str, canonical_name: str) -> None:
        self._aliases[(alias.upper(), country_code.upper())] = canonical_name.upper()

    def resolve_place(self, raw_city: str, country_code: str) -> str | None:
        return self._aliases.get((raw_city.upper(), country_code.upper()))

    def to_alias_dict(self) -> dict[str, str]:
        """Export as a flat dict suitable for Rust/Python normalizer place_aliases parameter.

        Format: {"ALIAS:CC": "CANONICAL", ...}
        """
        return {f"{alias}:{cc}": canonical for (alias, cc), canonical in self._aliases.items()}

    @log_call("load_from_db")
    async def load_from_db(self, conn: object) -> None:
        """Load all aliases from the mdm.semantic_place_alias table.

        conn should be an asyncpg.Connection.
        """
        rows = await conn.fetch(  # type: ignore[union-attr]
            """
            SELECT spa.alias, sp.country_code, sp.canonical_name
            FROM mdm.semantic_place_alias spa
            JOIN mdm.semantic_place sp ON sp.place_id = spa.place_id
            """
        )
        for row in rows:
            self.insert(row["alias"], row["country_code"], row["canonical_name"])
