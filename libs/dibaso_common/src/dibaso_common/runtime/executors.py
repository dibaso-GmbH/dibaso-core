from __future__ import annotations

import os
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache

from .free_threading import detect_threading_mode


@lru_cache(maxsize=1)
def cpu_executor() -> Executor:
    """Return the preferred executor for CPU-bound work.

    - If running a free-threaded build with GIL disabled => ThreadPoolExecutor scales across cores.
    - Otherwise => ProcessPoolExecutor avoids the GIL for CPU heavy work.

    You can override with DIBASO_CPU_EXECUTOR=threads|processes.
    """
    override = os.getenv("DIBASO_CPU_EXECUTOR", "").strip().lower()
    max_workers = int(os.getenv("DIBASO_CPU_WORKERS", "0") or "0")
    if max_workers <= 0:
        max_workers = os.cpu_count() or 4

    if override == "threads":
        return ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="dibaso-cpu")
    if override == "processes":
        return ProcessPoolExecutor(max_workers=max_workers)

    mode = detect_threading_mode()
    if mode.build_free_threaded and not mode.gil_enabled:
        return ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="dibaso-cpu")

    return ProcessPoolExecutor(max_workers=max_workers)
