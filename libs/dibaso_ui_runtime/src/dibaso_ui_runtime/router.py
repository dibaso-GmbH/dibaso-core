"""FastAPI router factory mounting /v1/ui generic routes.

The router is created once with a Registry + Pool. Plugins must have
been registered before bootstrap is called.
"""

from __future__ import annotations

from dibaso_common.observability import log_call

from typing import Any

from fastapi import APIRouter, Body, Depends, Header, Response

from dibaso_common.errors import AppError
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.ui_messages import resolve as resolve_ui_message

from .alias_service import AliasService
from .captcha_service import CaptchaService
from .default_card_view import build_default_card_view
from .delete_service import DeleteService
from .etag import compute_etag
from .models import (
    CaptchaAnswer,
    DeleteCommitRequest,
    DeletePreviewRequest,
    PreferencesPutPayload,
    RenameBusinessKeyRequest,
    RenamePkRequest,
)
from .prefs_service import PreferencesService
from .preview_tokens import PreviewTokenStore
from .registry import EntityRegistry
from .validators import validate_patch

__all__ = ["build_router"]


def build_router(
    *,
    pool: asyncpg.Pool,
    registry: EntityRegistry,
    captcha: CaptchaService | None = None,
    delete_service: Any | None = None,
) -> APIRouter:
    router = APIRouter(prefix="/v1/ui", tags=["ui-runtime"])  # allowed-prefix-dup: disjoint endpoints under shared base
    prefs = PreferencesService(pool)
    alias = AliasService(pool)
    captcha = captcha or CaptchaService()
    delete_service = delete_service or DeleteService(
        token_store=PreviewTokenStore(), pool=pool
    )

    def _delete_registration(entity: str):
        return registry.require_capability(
            entity, capability="delete", attribute="delete"
        )

    def _confirmation_text(delete_reg: Any, locale: str | None, count: int) -> str:
        key = (
            delete_reg.title_plural_key
            if count != 1 and delete_reg.title_plural_key
            else delete_reg.title_key
        )
        return resolve_ui_message(key, locale) if key else delete_reg.entity_key

    def _header_etags(if_match: str | None) -> list[str]:
        if not if_match:
            return []
        return [part.strip() for part in if_match.split(",") if part.strip()]

    # ------------------------------------------------------------------
    # Schema + Views
    # ------------------------------------------------------------------
    @router.get("/entities/{entity}/schema")
    @log_call("get_schema")
    async def get_schema(
        entity: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_list(ctx)
        return await reg.schema_provider.entity_schema(ctx)

    @router.get("/views/{entity}/{view_key}/list")
    @log_call("get_list_view")
    async def get_list_view(
        entity: str,
        view_key: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_list(ctx)
        return await reg.schema_provider.list_view(ctx, view_key)

    @router.get("/views/{entity}/{view_key}/card")
    @log_call("get_card_view")
    async def get_card_view(
        entity: str,
        view_key: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_read(ctx, pk="")
        try:
            return await reg.schema_provider.card_view(ctx, view_key)
        except NotImplementedError:
            schema = await reg.schema_provider.entity_schema(ctx)
            try:
                profile = await reg.schema_provider.role_profile(ctx, view_key)
            except Exception:
                profile = None
            return build_default_card_view(schema, profile, view_key)

    @router.get("/role-profiles/{entity}/{view_key}")
    @log_call("get_role_profile")
    async def get_role_profile(
        entity: str,
        view_key: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_list(ctx)
        return await reg.schema_provider.role_profile(ctx, view_key)

    # ------------------------------------------------------------------
    # Preferences
    # ------------------------------------------------------------------
    async def _defaults(ctx: SecurityContext, entity: str, view_key: str) -> dict[str, Any]:
        reg = registry.get(entity)
        try:
            profile = await reg.schema_provider.role_profile(ctx, view_key)
        except Exception:
            profile = {}
        return {
            "visibleColumns": profile.get("defaultVisibleColumns", []),
            "pinnedColumns": profile.get("defaultPinnedColumns", []),
            "sort": profile.get("defaultSort", []),
            "expandedSections": profile.get("defaultExpandedSections", []),
        }

    @router.get("/preferences/{entity}/{view_key}")
    @log_call("get_preferences")
    async def get_preferences(
        entity: str,
        view_key: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_prefs_read(ctx, view_key)
        return await prefs.get(ctx, entity, view_key, await _defaults(ctx, entity, view_key))

    @router.put("/preferences/{entity}/{view_key}")
    @log_call("put_preferences")
    async def put_preferences(
        entity: str,
        view_key: str,
        payload: PreferencesPutPayload,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_prefs_write(ctx, view_key)
        return await prefs.put(
            ctx, entity, view_key, payload.preferences, await _defaults(ctx, entity, view_key)
        )

    @router.delete("/preferences/{entity}/{view_key}", status_code=204)
    @log_call("delete_preferences")
    async def delete_preferences(
        entity: str,
        view_key: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> Response:
        reg = registry.get(entity)
        reg.policy.authorize_prefs_write(ctx, view_key)
        await prefs.delete(ctx, entity, view_key)
        return Response(status_code=204)

    # ------------------------------------------------------------------
    # Data
    # ------------------------------------------------------------------
    @router.post("/data/{entity}/list")
    @log_call("list_records")
    async def list_records(
        entity: str,
        payload: dict[str, Any] = Body(default_factory=dict),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_list(ctx)
        return await reg.reader.list_records(ctx, payload)

    @router.get("/data/{entity}/{pk}")
    @log_call("read_record")
    async def read_record(
        entity: str,
        pk: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        reg.policy.authorize_read(ctx, pk)
        record = await reg.reader.read_record(ctx, pk)
        if record is None:
            raise AppError("NOT_FOUND", meta={"entity": entity, "pk": pk})
        etag = compute_etag(record)
        return {"record": record, "_etag": etag, "evaluatedConditions": {}}

    @router.post("/data/{entity}", status_code=201)
    @log_call("create_record")
    async def create_record(
        entity: str,
        payload: dict[str, Any] = Body(...),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        writer = registry.require_capability(entity, capability="create", attribute="writer")
        reg.policy.authorize_create(ctx)
        schema = await reg.schema_provider.entity_schema(ctx)
        validate_patch(schema, payload)
        record = await writer.create_record(ctx, payload)
        return {"record": record, "_etag": compute_etag(record), "evaluatedConditions": {}}

    @router.patch("/data/{entity}/{pk}")
    @log_call("patch_record")
    async def patch_record(
        entity: str,
        pk: str,
        payload: dict[str, Any] = Body(...),
        if_match: str | None = Header(default=None, alias="If-Match"),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        writer = registry.require_capability(entity, capability="patch", attribute="writer")
        if not if_match:
            raise AppError("ETAG_MISSING")
        reg.policy.authorize_patch(ctx, pk, payload)
        schema = await reg.schema_provider.entity_schema(ctx)
        validate_patch(schema, payload)
        record = await writer.patch_record(ctx, pk, payload, if_match)
        return {"record": record, "_etag": compute_etag(record), "evaluatedConditions": {}}

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------
    @router.post("/data/{entity}/delete-preview")
    @log_call("delete_preview")
    async def delete_preview(
        entity: str,
        payload: DeletePreviewRequest,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        delete_reg = _delete_registration(entity)
        for pk in payload.pk_values:
            reg.policy.authorize_delete(ctx, pk)
        result = await delete_service.preview(
            ctx=ctx,
            registration=delete_reg,
            pk_values=payload.pk_values,
            confirmation_text=_confirmation_text(
                delete_reg, ctx.locale, len(payload.pk_values)
            ),
        )
        return result.to_dict() if hasattr(result, "to_dict") else result

    @router.delete("/data/{entity}/{pk}")
    @log_call("delete_record")
    async def delete_record(
        entity: str,
        pk: str,
        payload: DeleteCommitRequest,
        if_match: str | None = Header(default=None, alias="If-Match"),
        preview_token_header: str | None = Header(
            default=None, alias="X-Delete-Preview-Token"
        ),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        delete_reg = _delete_registration(entity)
        reg.policy.authorize_delete(ctx, pk)
        etags = payload.if_match or _header_etags(if_match)
        preview_token = payload.preview_token or preview_token_header
        if not preview_token:
            raise AppError(
                "ENTITY_DELETE_PREVIEW_EXPIRED",
                meta={"entity_key": entity},
            )
        return await delete_service.commit(
            ctx=ctx,
            registration=delete_reg,
            pk_values=[pk],
            if_match_etags=etags,
            preview_token=preview_token,
            confirmation_text=payload.confirmation_text,
            expected_confirmation_text=_confirmation_text(delete_reg, ctx.locale, 1),
        )

    @router.post("/data/{entity}/delete-batch")
    @log_call("delete_batch")
    async def delete_batch(
        entity: str,
        payload: dict[str, Any] = Body(...),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        pk_values = list(payload.get("pk_values") or [])
        commit = DeleteCommitRequest(
            confirmation_text=payload.get("confirmation_text", ""),
            if_match=list(payload.get("if_match") or []),
            preview_token=payload.get("preview_token"),
        )
        reg = registry.get(entity)
        delete_reg = _delete_registration(entity)
        for pk in pk_values:
            reg.policy.authorize_delete(ctx, pk)
        if not commit.preview_token:
            raise AppError(
                "ENTITY_DELETE_PREVIEW_EXPIRED",
                meta={"entity_key": entity},
            )
        return await delete_service.commit(
            ctx=ctx,
            registration=delete_reg,
            pk_values=pk_values,
            if_match_etags=commit.if_match,
            preview_token=commit.preview_token,
            confirmation_text=commit.confirmation_text,
            expected_confirmation_text=_confirmation_text(
                delete_reg, ctx.locale, len(pk_values)
            ),
        )

    # ------------------------------------------------------------------
    # Rename
    # ------------------------------------------------------------------
    @router.post("/data/{entity}/{pk}/rename-business-key")
    @log_call("rename_business_key")
    async def rename_business_key(
        entity: str,
        pk: str,
        payload: RenameBusinessKeyRequest,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        rename = registry.require_capability(entity, capability="rename_business_key", attribute="rename")
        reg.policy.authorize_rename_business_key(ctx, pk)
        captcha.verify(payload.captcha.challenge_id, payload.captcha.answer)
        result = await rename.rename_business_key(ctx, pk, payload.new_value)
        # Caller is responsible for recording alias rows if needed.
        return result

    @router.post("/data/{entity}/{pk}/rename-pk")
    @log_call("rename_pk")
    async def rename_pk(
        entity: str,
        pk: str,
        payload: RenamePkRequest,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        reg = registry.get(entity)
        if not reg.pk_rename_enabled:
            raise AppError("PK_RENAME_NOT_ENABLED", meta={"entity": entity})
        rename = registry.require_capability(entity, capability="rename_pk", attribute="rename")
        reg.policy.authorize_rename_pk(ctx, pk)
        if payload.captcha_1.challenge_id == payload.captcha_2.challenge_id:
            raise AppError("PK_RENAME_CAPTCHA_REQUIRED_DOUBLE")
        captcha.verify(payload.captcha_1.challenge_id, payload.captcha_1.answer)
        captcha.verify(payload.captcha_2.challenge_id, payload.captcha_2.answer)
        return await rename.rename_pk(ctx, pk, payload.new_pk)

    # ------------------------------------------------------------------
    # CAPTCHA + alias
    # ------------------------------------------------------------------
    @router.get("/security/captcha/math")
    @log_call("issue_captcha")
    async def issue_captcha(
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        ch = captcha.issue()
        return {
            "challenge_id": ch.challenge_id,
            "question": ch.question,
            "expires_at": str(ch.expires_at),
        }

    @router.get("/alias/{entity}/{old_id}")
    @log_call("resolve_alias")
    async def resolve_alias(
        entity: str,
        old_id: str,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict[str, Any]:
        registry.get(entity)  # validate entity is known
        result = await alias.resolve(ctx, entity=entity, old_value=old_id)
        if result is None:
            raise AppError("NOT_FOUND", meta={"entity": entity, "pk": old_id})
        return result

    return router
