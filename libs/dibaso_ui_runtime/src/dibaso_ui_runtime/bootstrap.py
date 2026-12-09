"""Composition-root entry point: builds the registry, card-view overlay and ``/v1/ui`` router once at startup."""

import logging
import os

from dibaso_common.optional_deps import asyncpg
from fastapi import APIRouter

from .captcha_service import CaptchaService
from .registry import EntityRegistry
from .router import build_router
from .ui_overlay import UiDiffOverlay

log = logging.getLogger("dibaso.ui_runtime")


def bootstrap_ui_runtime(
    *, pool: asyncpg.Pool, captcha: CaptchaService | None = None
) -> tuple[APIRouter, EntityRegistry, UiDiffOverlay]:
    registry = EntityRegistry()
    ui_overlay = UiDiffOverlay()
    workers = int(os.environ.get("WEB_CONCURRENCY") or "1")
    if workers > 1:
        log.warning(
            "ui_runtime CAPTCHA is in-process; WEB_CONCURRENCY=%d will cause "
            "verification to fail across workers. Move to Redis for prod.",
            workers,
        )
    router = build_router(pool=pool, registry=registry, captcha=captcha, ui_overlay=ui_overlay)
    return router, registry, ui_overlay
