"""Pydantic request bodies of the generic ``/v1/ui`` routes."""

from typing import Any

from pydantic import BaseModel, Field


class PreferencesPutPayload(BaseModel):
    preferences: dict[str, Any]


class CaptchaAnswer(BaseModel):
    challenge_id: str
    answer: int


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
