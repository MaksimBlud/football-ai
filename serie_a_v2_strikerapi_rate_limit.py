"""Conservative process-local pacing for StrikerAPI free-tier requests.

The current terms allow 10 calls/minute while an account balance is below 100
credits. A 6.1-second minimum interval stays below that ceiling. The shared
singleton is imported by both get_game and get_line_at_time clients, so those
requests share pacing within one capture process. This module performs no I/O
except sleeping between explicitly requested API calls.
"""
from __future__ import annotations

import math
import threading
import time
from typing import Callable


DEFAULT_MINIMUM_INTERVAL_SECONDS = 6.1


class StrikerApiRateLimiter:
    """Serialize explicit StrikerAPI calls at a conservative free-tier rate."""

    def __init__(
        self,
        *,
        minimum_interval_seconds: float = DEFAULT_MINIMUM_INTERVAL_SECONDS,
        monotonic: Callable[[], float] | None = None,
        sleep: Callable[[float], None] | None = None,
    ) -> None:
        if (
            isinstance(minimum_interval_seconds, bool)
            or not isinstance(minimum_interval_seconds, (int, float))
            or not math.isfinite(float(minimum_interval_seconds))
            or float(minimum_interval_seconds) <= 0
        ):
            raise ValueError("minimum_interval_seconds must be finite and positive")
        if monotonic is not None and not callable(monotonic):
            raise ValueError("monotonic must be callable")
        if sleep is not None and not callable(sleep):
            raise ValueError("sleep must be callable")
        self.minimum_interval_seconds = float(minimum_interval_seconds)
        self._monotonic = monotonic or time.monotonic
        self._sleep = sleep or time.sleep
        self._last_request_started: float | None = None
        self._lock = threading.Lock()

    @staticmethod
    def _clock_value(value: object) -> float:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
        ):
            raise ValueError("monotonic clock must return a finite number")
        return float(value)

    def wait(self) -> float:
        """Wait until one request can start without exceeding the configured rate."""
        with self._lock:
            now = self._clock_value(self._monotonic())
            if self._last_request_started is not None:
                elapsed = now - self._last_request_started
                if elapsed < 0:
                    raise ValueError("monotonic clock moved backwards")
                remaining = self.minimum_interval_seconds - elapsed
                if remaining > 0:
                    self._sleep(remaining)
                    now = self._clock_value(self._monotonic())
                    if now - self._last_request_started < self.minimum_interval_seconds:
                        raise ValueError("sleep did not advance the monotonic clock enough")
            self._last_request_started = now
            return now


DEFAULT_STRIKERAPI_RATE_LIMITER = StrikerApiRateLimiter()
