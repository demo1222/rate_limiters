"""Sliding window counter rate limiter implementation."""

from __future__ import annotations

import threading
import time


class SlidingWindowCounter:
    """Rate limiter that estimates usage from the current and previous windows."""

    def __init__(self, max_requests: int, window_size: float) -> None:
        if max_requests <= 0:
            raise ValueError("max_requests must be greater than 0")
        if window_size <= 0:
            raise ValueError("window_size must be greater than 0")

        self.max_requests = max_requests
        self.window_size = window_size
        self._window_start = time.monotonic()
        self._current_count = 0
        self._previous_count = 0
        self._lock = threading.Lock()

    def allow_request(self) -> bool:
        with self._lock:
            now = time.monotonic()
            self._advance_window(now)

            estimated_count = self._estimated_count(now)
            if estimated_count >= self.max_requests:
                return False

            self._current_count += 1
            return True

    def _advance_window(self, now: float) -> None:
        elapsed = now - self._window_start
        if elapsed < self.window_size:
            return

        windows_passed = int(elapsed // self.window_size)
        if windows_passed == 1:
            self._previous_count = self._current_count
        else:
            self._previous_count = 0

        self._current_count = 0
        self._window_start += windows_passed * self.window_size

    def _estimated_count(self, now: float) -> float:
        elapsed = now - self._window_start
        previous_weight = max(0.0, 1.0 - (elapsed / self.window_size))
        return self._current_count + (self._previous_count * previous_weight)

    @property
    def request_count(self) -> float:
        with self._lock:
            now = time.monotonic()
            self._advance_window(now)
            return self._estimated_count(now)
