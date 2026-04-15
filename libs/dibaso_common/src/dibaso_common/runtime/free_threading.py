from __future__ import annotations

import os
import sys
import sysconfig
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThreadingMode:
    gil_enabled: bool
    build_free_threaded: bool


def detect_threading_mode() -> ThreadingMode:
    """Detect whether we're running on a free-threaded build and whether the GIL is enabled.

    Python provides a free-threaded build (GIL optional) starting in 3.13+.
    In that build, the GIL can be toggled via PYTHON_GIL or -X gil.
    """
    # Determine if this Python *build* supports GIL-disabled.
    build_free_threaded = bool(sysconfig.get_config_var("Py_GIL_DISABLED"))

    # Determine if the GIL is currently enabled at runtime.
    gil_enabled = True
    if hasattr(sys, "_is_gil_enabled"):
        try:
            gil_enabled = bool(sys._is_gil_enabled())  # type: ignore[attr-defined]
        except Exception:
            gil_enabled = True

    return ThreadingMode(gil_enabled=gil_enabled, build_free_threaded=build_free_threaded)


def explain_threading_mode() -> str:
    m = detect_threading_mode()
    parts = [
        f"build_free_threaded={m.build_free_threaded}",
        f"gil_enabled={m.gil_enabled}",
    ]
    # For operators: show what might influence it.
    if m.build_free_threaded:
        parts.append(f"PYTHON_GIL={os.getenv('PYTHON_GIL', '')!r}")
    return ", ".join(parts)



def is_free_threaded() -> bool:
    """Backward-compatible helper returning whether the interpreter is running without the GIL."""
    mode = detect_threading_mode()
    return mode.build_free_threaded and not mode.gil_enabled
