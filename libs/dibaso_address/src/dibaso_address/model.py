"""``RefAddress``: one official address in the shape every country provider produces."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RefAddress:
    ref_address_id: str
    ref_street_id: str
    street_names: tuple[str, ...]
    house_numbers: tuple[str, ...]
    postcode: str
    locality: str
    municipality_code: str
    status: str
