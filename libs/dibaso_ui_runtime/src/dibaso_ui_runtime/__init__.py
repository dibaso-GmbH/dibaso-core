"""dibaso_ui_runtime — framework-level generic entity UI runtime.

This package owns the generic EntityRegistry, FastAPI router factory,
per-user preferences service, default card view builder, math-CAPTCHA
service, and identifier-alias service.

It must never depend on dibaso_examples. Example domain plugins (e.g.
customer) live in dibaso_examples and register themselves against this
runtime via ``register_ui_entities(registry)``.

P0 scaffold — concrete implementations land in P1+.
See ``_devel/021_execution_plan.yaml``.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__: list[str] = []
