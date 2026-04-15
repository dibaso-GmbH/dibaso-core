"""Platform eventing primitives.

Public API
----------
- :class:`EventEnvelope` — normalised event shape
- :class:`EventCategory` — coarse event classification
- :func:`build_envelope` — convenience factory
- :func:`serialize_envelope` / :func:`deserialize_envelope` — JSON round-trip
"""

from dibaso_common.eventing.categories import EventCategory
from dibaso_common.eventing.envelope import (
    EventEnvelope,
    build_envelope,
    deserialize_envelope,
    serialize_envelope,
)

__all__ = [
    "EventCategory",
    "EventEnvelope",
    "build_envelope",
    "deserialize_envelope",
    "serialize_envelope",
]
