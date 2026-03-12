"""Fixed window counter rate limiter implementation."""

from __future__ import annotations

import threading
import time


class FixedWindowCounter:
    """Rate limiter that counts requests in discrete time windows."""

    def __init__(self, max_requests: int, window_size: float) -> None:
        if max_requests <= 0:
            raise ValueError("max_requests must be greater than 0")
        if window_size <= 0:
            raise ValueError("window_size must be greater than 0")

        self.max_requests = max_requests
        self.window_size = window_size
        self._window_start = time.monotonic()
        self._request_count = 0
        self._lock = threading.Lock()

    def allow_request(self) -> bool:
        with self._lock:
            now = time.monotonic()
            if now - self._window_start >= self.window_size:
                self._window_start = now
                self._request_count = 0

            if self._request_count >= self.max_requests:
                return False

            self._request_count += 1
            return True

    @property
    def request_count(self) -> int:
        with self._lock:
            return self._request_count
