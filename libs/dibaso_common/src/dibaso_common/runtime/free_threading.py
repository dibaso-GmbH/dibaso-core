"""Detects a free-threaded (GIL-optional) interpreter build and whether the GIL is on at runtime."""

import os
import sys
import sysconfig
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ThreadingMode:
    gil_enabled: bool
    build_free_threaded: bool


def detect_threading_mode() -> ThreadingMode:
    return ThreadingMode(
        gil_enabled=sys._is_gil_enabled(),
        build_free_threaded=bool(sysconfig.get_config_var("Py_GIL_DISABLED")),
    )


def explain_threading_mode() -> str:
    m = detect_threading_mode()
    parts = [f"build_free_threaded={m.build_free_threaded}", f"gil_enabled={m.gil_enabled}"]
    if m.build_free_threaded:
        parts.append(f"PYTHON_GIL={os.getenv('PYTHON_GIL', '')!r}")
    return ", ".join(parts)


def is_free_threaded() -> bool:
    mode = detect_threading_mode()
    return mode.build_free_threaded and not mode.gil_enabled
