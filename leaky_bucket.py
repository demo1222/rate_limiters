"""Leaky bucket rate limiter implementation."""

from __future__ import annotations

import threading
import time


class LeakyBucket:
    """Rate limiter that processes requests at a constant leak rate.

    The bucket stores queued work up to ``capacity`` units. Incoming requests are
    allowed only when enough space remains after accounting for leaked work.
    """

    def __init__(self, capacity: int, leak_rate: float) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be greater than 0")
        if leak_rate <= 0:
            raise ValueError("leak_rate must be greater than 0")

        self.capacity = float(capacity)
        self.leak_rate = leak_rate
        self._water_level = 0.0
        self._last_check = time.monotonic()
        self._lock = threading.Lock()

    def allow_request(self, amount: int = 1) -> bool:
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

        with self._lock:
            self._leak()

            if self._water_level + amount > self.capacity:
                return False

            self._water_level += amount
            return True

    def _leak(self) -> None:
        now = time.monotonic()
        elapsed = now - self._last_check
        leaked = elapsed * self.leak_rate
        self._water_level = max(0.0, self._water_level - leaked)
        self._last_check = now

    @property
    def water_level(self) -> float:
        with self._lock:
            self._leak()
            return self._water_level
