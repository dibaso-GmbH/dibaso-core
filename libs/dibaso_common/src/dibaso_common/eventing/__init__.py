"""Platform event envelope and categories."""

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
