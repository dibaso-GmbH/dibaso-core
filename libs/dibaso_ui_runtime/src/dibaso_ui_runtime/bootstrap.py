"""Bootstrap helper — composition root calls this once at startup.

Usage in core_api.main::

    from dibaso_ui_runtime.bootstrap import bootstrap_ui_runtime
    from dibaso_examples import register_ui_entities

    router, registry, ui_overlay = bootstrap_ui_runtime(pool=_pool)
    register_ui_entities(registry, pool=_pool)
    app.include_router(router)
"""

from __future__ import annotations


import logging
import os
from typing import Any

from fastapi import APIRouter

from dibaso_common.optional_deps import asyncpg

from .captcha_service import CaptchaService
from .registry import EntityRegistry
from .router import build_router
from .ui_overlay import UiDiffOverlay

__all__ = ["bootstrap_ui_runtime"]

log = logging.getLogger("dibaso.ui_runtime")


def bootstrap_ui_runtime(
    *,
    pool: asyncpg.Pool,
    captcha: CaptchaService | None = None,
    ui_overlay: UiDiffOverlay | None = None,
) -> tuple[APIRouter, EntityRegistry, UiDiffOverlay]:
    registry = EntityRegistry()
    captcha = captcha or CaptchaService()
    ui_overlay = ui_overlay or UiDiffOverlay()
    # WARN in multi-worker prod-like environments (CAPTCHA is in-process).
    workers = int(os.environ.get("WEB_CONCURRENCY", "1") or "1")
    if workers > 1:
        log.warning(
            "ui_runtime CAPTCHA is in-process; WEB_CONCURRENCY=%d will cause "
            "verification to fail across workers. Move to Redis for prod.",
            workers,
        )
    router = build_router(
        pool=pool, registry=registry, captcha=captcha, ui_overlay=ui_overlay
    )
    return router, registry, ui_overlay
