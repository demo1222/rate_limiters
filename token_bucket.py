"""Token bucket rate limiter implementation."""

from __future__ import annotations

import threading
import time


class TokenBucket:
    """Rate limiter that refills tokens over time up to a fixed capacity."""

    def __init__(self, capacity: int, refill_rate: float) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be greater than 0")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be greater than 0")

        self.capacity = float(capacity)
        self.refill_rate = refill_rate
        self._tokens = float(capacity)
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def allow_request(self, tokens: int = 1) -> bool:
        if tokens <= 0:
            raise ValueError("tokens must be greater than 0")

        with self._lock:
            self._refill()

            if self._tokens < tokens:
                return False

            self._tokens -= tokens
            return True

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = now - self._last_refill
        replenished = elapsed * self.refill_rate
        self._tokens = min(self.capacity, self._tokens + replenished)
        self._last_refill = now

    @property
    def tokens(self) -> float:
        with self._lock:
            self._refill()
            return self._tokens
