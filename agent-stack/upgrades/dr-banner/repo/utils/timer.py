"""Monotonic stopwatch used for per-variant render timings."""

from __future__ import annotations

import time
from types import TracebackType


class Stopwatch:
    def __init__(self) -> None:
        self.elapsed_ms: int = 0
        self._start_ns: int = 0

    def __enter__(self) -> Stopwatch:
        self._start_ns = time.perf_counter_ns()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.elapsed_ms = max(0, round((time.perf_counter_ns() - self._start_ns) / 1_000_000))
