from __future__ import annotations

from .context import clear_request_context


def reset_observability_context() -> None:
    clear_request_context()
