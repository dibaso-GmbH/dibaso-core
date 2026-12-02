"""Domain enums for the Collaboration Foundation."""

from __future__ import annotations

from enum import StrEnum


class VisibilityScope(StrEnum):
    TENANT_INTERNAL = "TENANT_INTERNAL"
    GROUP_SHARED = "GROUP_SHARED"
    OWNER_CONFIDENTIAL = "OWNER_CONFIDENTIAL"
    PROJECT_MEMBERS = "PROJECT_MEMBERS"
    PROJECT_INTERNAL = "PROJECT_INTERNAL"
    EXPLICIT_ACL = "EXPLICIT_ACL"


class ThreadKind(StrEnum):
    DISCUSSION = "discussion"
    REVIEW = "review"
    APPROVAL = "approval"


class ThreadStatus(StrEnum):
    OPEN = "open"
    RESOLVED = "resolved"
    CLOSED = "closed"


class DeliveryState(StrEnum):
    PENDING = "PENDING"
    DELIVERED = "DELIVERED"
    READ = "READ"
    DISMISSED = "DISMISSED"
    FAILED = "FAILED"


class SelectorType(StrEnum):
    WHOLE_RESOURCE = "WHOLE_RESOURCE"
    TEXT_QUOTE = "TEXT_QUOTE"
    TEXT_POSITION = "TEXT_POSITION"
    PDF_PAGE_BOX = "PDF_PAGE_BOX"
    IMAGE_REGION = "IMAGE_REGION"
    EMAIL_PART = "EMAIL_PART"


class PrincipalBoundary(StrEnum):
    INTERNAL = "INTERNAL"
    EXTERNAL = "EXTERNAL"


# Scopes that are restricted to internal principals only
INTERNAL_ONLY_SCOPES = frozenset(
    {
        VisibilityScope.TENANT_INTERNAL,
        VisibilityScope.PROJECT_INTERNAL,
    }
)
