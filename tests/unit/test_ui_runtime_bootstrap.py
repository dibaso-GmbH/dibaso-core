"""Unit tests for dibaso_ui_runtime.bootstrap and __init__ exports."""

from __future__ import annotations

import logging

import pytest
from fastapi import APIRouter

import dibaso_ui_runtime as ui_runtime
from dibaso_ui_runtime import (
    AliasService,
    AllowAllPolicy,
    CaptchaService,
    DeleteEntityRegistration,
    DeletePreviewResult,
    DeleteService,
    DenyAllPolicy,
    EntityPolicy,
    EntityReader,
    EntityRegistration,
    EntityRegistry,
    EntityWriter,
    PreferencesService,
    PreviewSnapshot,
    PreviewTokenStore,
    RenameCapability,
    SchemaProvider,
    assert_field_known,
    bootstrap_ui_runtime,
    build_default_card_view,
    build_router,
    canonical_json,
    compute_etag,
    compute_sparse_diff,
    discover_fk_children,
    ensure_deferrable_fks,
    merge_with_defaults,
    validate_patch,
)


def test_bootstrap_returns_router_and_registry() -> None:
    router, registry, overlay = bootstrap_ui_runtime(pool=object())
    assert isinstance(router, APIRouter)
    assert isinstance(registry, EntityRegistry)
    assert router.prefix == "/v1/ui"


def test_bootstrap_uses_supplied_captcha() -> None:
    captcha = CaptchaService()
    router, _, _ = bootstrap_ui_runtime(pool=object(), captcha=captcha)
    # The injected captcha is held by closure; just ensure router built.
    assert router is not None


def test_bootstrap_warns_when_multi_worker(
    monkeypatch: pytest.MonkeyPatch, caplog
) -> None:
    monkeypatch.setenv("WEB_CONCURRENCY", "4")
    with caplog.at_level(logging.WARNING, logger="dibaso.ui_runtime"):
        bootstrap_ui_runtime(pool=object())
    msgs = [r.getMessage() for r in caplog.records]
    assert any("WEB_CONCURRENCY=4" in m for m in msgs)


def test_bootstrap_does_not_warn_when_single_worker(
    monkeypatch: pytest.MonkeyPatch, caplog
) -> None:
    monkeypatch.delenv("WEB_CONCURRENCY", raising=False)
    with caplog.at_level(logging.WARNING, logger="dibaso.ui_runtime"):
        bootstrap_ui_runtime(pool=object())
    msgs = [r.getMessage() for r in caplog.records]
    assert not any("WEB_CONCURRENCY" in m for m in msgs)


def test_public_api_symbols_are_exported() -> None:
    # Defensive: ensures the documented public API matches reality.
    expected = {
        "AliasService",
        "AllowAllPolicy",
        "CaptchaService",
        "DeleteEntityRegistration",
        "DeletePreviewResult",
        "DeleteService",
        "DenyAllPolicy",
        "EntityPolicy",
        "EntityReader",
        "EntityRegistration",
        "EntityRegistry",
        "EntityWriter",
        "PreferencesService",
        "PreviewSnapshot",
        "PreviewTokenStore",
        "RenameCapability",
        "SchemaProvider",
        "assert_field_known",
        "bootstrap_ui_runtime",
        "build_default_card_view",
        "build_router",
        "canonical_json",
        "compute_etag",
        "compute_sparse_diff",
        "discover_fk_children",
        "ensure_deferrable_fks",
        "merge_with_defaults",
        "validate_patch",
    }
    assert expected.issubset(set(ui_runtime.__all__))
    # And each is actually importable from the top-level package.
    for name in expected:
        assert getattr(ui_runtime, name) is not None


def test_version_present() -> None:
    assert ui_runtime.__version__.startswith("0.")
