"""Contact normalization: Rust backend with a pure-Python fallback, and place aliases."""

import hashlib
import re
from dataclasses import dataclass

from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_party.text import canonical_token, cologne_phonetic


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


_TITLES = re.compile(
    r"(?:(?:PROF|DR|MED|DIPL|ING|MAG|LIC|HERR|FRAU|HR|FR|MRS?|MS|MISS|MME)(?: |$))*"
)


class PythonFallbackNormalizer:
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
        country_code = canonical_token(country_code)
        city_key = canonical_token(city)
        street_key = canonical_token(street_line)
        postal_key = canonical_token(postal_code)
        first_canon = canonical_token(first_name)
        last_canon = canonical_token(last_name)
        first_key = first_canon.replace(" ", "")
        last_key = last_canon.replace(" ", "")
        city_key = next(
            (
                canonical.upper()
                for alias, canonical in (place_aliases or {}).items()
                if alias.upper() == f"{city_key}:{country_code}"
            ),
            city_key,
        )
        full_name = f"{first_canon} {last_canon}".strip()
        title = _TITLES.match(full_name).group()
        name = full_name[len(title) :].split()
        cut = max(0, len(name) - max(1, len(last_canon.split())))
        surname_norm = " ".join(name[cut:])
        given_name_tokens = tuple(NameToken(token=t, is_initial=len(t) == 1) for t in name[:cut])
        surname_cologne = cologne_phonetic(surname_norm)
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
            title=title.strip(),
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
