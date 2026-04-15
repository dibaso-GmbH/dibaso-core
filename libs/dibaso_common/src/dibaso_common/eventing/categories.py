"""Platform-wide event categories.

These are broad classification buckets for events flowing through the
platform.  Subsystem-specific *event types* (e.g. ``collab.comment.created``)
live in their own libraries — see ``dibaso_collaboration.events`` for the
collaboration-specific wrappers that use these categories.
"""

from enum import StrEnum


class EventCategory(StrEnum):
    """Coarse category used to route and filter platform events."""

    COLLABORATION = "collaboration"
    APPROVAL = "approval"
    EXTENSION = "extension"
    WORKER = "worker"
    WORKFLOW = "workflow"
    GATEWAY = "gateway"
    SECURITY = "security"
    SYSTEM = "system"
