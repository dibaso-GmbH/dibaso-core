"""Coarse categories that route and filter platform events; event types live in their libraries."""

from enum import StrEnum


class EventCategory(StrEnum):
    COLLABORATION = "collaboration"
    APPROVAL = "approval"
    EXTENSION = "extension"
    WORKER = "worker"
    WORKFLOW = "workflow"
    GATEWAY = "gateway"
    SECURITY = "security"
    SYSTEM = "system"
