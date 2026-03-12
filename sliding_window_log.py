"""Sliding window log rate limiter implementation."""

from __future__ import annotations

from collections import deque
import threading
import time


class SlidingWindowLog:
    """Rate limiter that stores timestamps for each accepted request."""

    def __init__(self, max_requests: int, window_size: float) -> None:
        if max_requests <= 0:
            raise ValueError("max_requests must be greater than 0")
        if window_size <= 0:
            raise ValueError("window_size must be greater than 0")

        self.max_requests = max_requests
        self.window_size = window_size
        self._timestamps: deque[float] = deque()
        self._lock = threading.Lock()

    def allow_request(self) -> bool:
        with self._lock:
            now = time.monotonic()
            self._evict_old_requests(now)

            if len(self._timestamps) >= self.max_requests:
                return False

            self._timestamps.append(now)
            return True

    def _evict_old_requests(self, now: float) -> None:
        cutoff = now - self.window_size
        while self._timestamps and self._timestamps[0] <= cutoff:
            self._timestamps.popleft()

    @property
    def request_count(self) -> int:
        with self._lock:
            self._evict_old_requests(time.monotonic())
            return len(self._timestamps)
