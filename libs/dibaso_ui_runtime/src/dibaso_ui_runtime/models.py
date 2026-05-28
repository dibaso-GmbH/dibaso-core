"""Pydantic response models for the generic /v1/ui routes.

Kept intentionally permissive on the record payload (``dict[str, Any]``)
because each plugin defines its own field set via its SchemaProvider.
"""

from __future__ import annotations


from typing import Any, Literal

from pydantic import BaseModel, Field

__all__ = [
    "RecordResponse",
    "PreferencesResponse",
    "PreferencesPutPayload",
    "CaptchaIssued",
    "CaptchaAnswer",
    "AliasResolved",
    "DeleteCommitRequest",
    "DeletePreviewRequest",
    "RenameBusinessKeyRequest",
    "RenamePkRequest",
]


class RecordResponse(BaseModel):
    record: dict[str, Any]
    etag: str = Field(alias="_etag")
    evaluatedConditions: dict[str, bool] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}


class PreferencesResponse(BaseModel):
    preferences: dict[str, Any]
    meta: dict[str, Any] = Field(default_factory=dict)


class PreferencesPutPayload(BaseModel):
    preferences: dict[str, Any]


class CaptchaIssued(BaseModel):
    challenge_id: str
    question: str
    expires_at: str  # ISO-8601


class CaptchaAnswer(BaseModel):
    challenge_id: str
    answer: int


class AliasResolved(BaseModel):
    entity: str
    alias_kind: Literal["pk", "business_key"]
    old_value: str
    new_value: str


class DeletePreviewRequest(BaseModel):
    pk_values: list[str]


class DeleteCommitRequest(BaseModel):
    confirmation_text: str
    if_match: list[str] = Field(default_factory=list)
    preview_token: str | None = None


class RenameBusinessKeyRequest(BaseModel):
    new_value: str
    captcha: CaptchaAnswer


class RenamePkRequest(BaseModel):
    new_pk: str
    captcha_1: CaptchaAnswer
    captcha_2: CaptchaAnswer
