"""Executor for CPU-bound work."""

import os
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache

from .free_threading import is_free_threaded


@lru_cache(maxsize=1)
def cpu_executor() -> Executor:
    """Threads on a free-threaded interpreter without GIL, else processes.

    ``DIBASO_CPU_EXECUTOR=threads|processes`` overrides; ``DIBASO_CPU_WORKERS`` sets the pool size.
    """
    override = os.getenv("DIBASO_CPU_EXECUTOR", "").strip().lower()
    max_workers = int(os.getenv("DIBASO_CPU_WORKERS", "0") or "0")
    if max_workers <= 0:
        max_workers = os.cpu_count() or 4
    if override == "threads" or (override != "processes" and is_free_threaded()):
        return ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="dibaso-cpu")
    return ProcessPoolExecutor(max_workers=max_workers)
