"""Contact normalization: Rust backend with a pure-Python fallback, Cologne phonetic and place aliases."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass

from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg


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
    surname_norm: str = ""
    given_names_norm: str = ""
    given_name_tokens: tuple[NameToken, ...] = ()
    title: str = ""
    surname_cologne: str = ""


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


def _strip_accents(value: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c))


def _canonical_token(value: str) -> str:
    return re.sub(r"[^A-Z0-9]+", " ", _strip_accents(value).upper()).strip()


def _cologne_phonetic(name: str) -> str:
    """Cologne phonetic (Koelner Phonetik) code of a name."""
    chars = [c for c in _strip_accents(name).upper() if c.isalpha()]
    if not chars:
        return ""
    codes: list[int] = []
    for i, ch in enumerate(chars):
        prev_ch = chars[i - 1] if i > 0 else None
        next_ch = chars[i + 1] if i + 1 < len(chars) else None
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


class PythonFallbackNormalizer:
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
                if not rest or rest[0] == " ":
                    return rest.strip(), prefix.rstrip(".")
            no_dot = prefix.rstrip(".")
            if no_dot and canonical_name.startswith(no_dot):
                rest = canonical_name[len(no_dot) :]
                if not rest or rest[0] in ". ":
                    return rest.lstrip(".").strip(), no_dot
        return canonical_name, ""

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
        if place_aliases:
            city_key = place_aliases.get(f"{city_key}:{country_code}", city_key)

        stripped, title = self._strip_title(f"{first_canon} {last_canon}")
        *given_parts, surname_norm = stripped.split() or [""]
        given_name_tokens = tuple(
            NameToken(
                token=t.rstrip("."), is_initial=len(t) == 1 or (len(t) == 2 and t.endswith("."))
            )
            for t in " ".join(given_parts).replace("-", " ").split()
        )
        surname_cologne = _cologne_phonetic(surname_norm)
        full_name_key = f"{first_key}|{last_key}"
        return ContactNormalization(
            country_code=country_code,
            postal_code=postal_key,
            city=city_key,
            street_line=street_key,
            first_name_key=first_key,
            last_name_key=last_key,
            full_name_key=full_name_key,
            phonetic_tokens=(
                full_name_key,
                f"LN:{last_key}",
                f"FN:{first_key}",
                f"CLN:{surname_cologne}",
            ),
            address_hash=hashlib.sha256(
                f"{country_code}|{postal_key}|{city_key}|{street_key}".encode()
            ).hexdigest(),
            backend="python-fallback",
            surname_norm=surname_norm,
            given_names_norm=" ".join(t.token for t in given_name_tokens),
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
            given_name_tokens=tuple(
                NameToken(token=t["token"], is_initial=t["is_initial"])
                for t in payload.get("given_name_tokens", [])
            ),
            title=payload.get("title", ""),
            surname_cologne=payload.get("surname_cologne", ""),
        )


def get_contact_normalizer() -> RustBackedNormalizer | PythonFallbackNormalizer:
    try:
        return RustBackedNormalizer()
    except Exception:
        return PythonFallbackNormalizer()


class PlaceAliasResolverPy:
    """Place aliases from mdm.semantic_place_alias as {"ALIAS:CC": "CANONICAL"} for the normalizers."""

    def __init__(self) -> None:
        self._aliases: dict[str, str] = {}

    def to_alias_dict(self) -> dict[str, str]:
        return dict(self._aliases)

    @log_call("load_from_db")
    async def load_from_db(self, conn: asyncpg.Connection) -> None:
        rows = await conn.fetch(
            """
            SELECT spa.alias, sp.country_code, sp.canonical_name
            FROM mdm.semantic_place_alias spa
            JOIN mdm.semantic_place sp ON sp.place_id = spa.place_id
            """
        )
        self._aliases.update(
            {
                f"{row['alias'].upper()}:{row['country_code'].upper()}": row[
                    "canonical_name"
                ].upper()
                for row in rows
            }
        )
