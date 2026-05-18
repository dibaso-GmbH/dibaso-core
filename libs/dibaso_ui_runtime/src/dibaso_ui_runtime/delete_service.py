"""Generic delete service orchestrating preview + commit.

P0 scaffold — the real implementation (advisory locks, etag re-check,
diverged-impact guard, audit + notification emission, hard/soft mode
branching) lands in P1.

See ``_devel/022_delete_cascade_plan.yaml`` sections 7, 8 and decision
records DR07–DR10.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .cascade_discovery import CascadeNode
from .preview_tokens import PreviewTokenStore

__all__ = ["DeleteService", "DeletePreviewResult"]


@dataclass
class DeletePreviewResult:
    """Server-side representation of the DeletePreview wire shape."""

    preview_token: str
    token_expires_at: float
    target_summary: dict[str, Any]
    cascade_roots: list[CascadeNode]
    total_impact: dict[str, int]
    blocked: bool
    confirmation_prompt: dict[str, str]


class DeleteService:
    """Orchestrates delete preview + commit for the generic UI runtime."""

    def __init__(self, *, token_store: PreviewTokenStore) -> None:
        self._tokens = token_store

    async def preview(self, *, ctx: Any, registration: Any, pk_values: list[str]) -> DeletePreviewResult:
        raise NotImplementedError(
            "DeleteService.preview is a P0 scaffold; implementation lands in P1"
        )

    async def commit(
        self,
        *,
        ctx: Any,
        registration: Any,
        pk_values: list[str],
        etag: str,
        preview_token: str,
        confirmation_text: str,
    ) -> None:
        raise NotImplementedError(
            "DeleteService.commit is a P0 scaffold; implementation lands in P1"
        )
