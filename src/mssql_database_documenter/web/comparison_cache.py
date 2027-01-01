"""Session-owned comparison results with finite residency and FIFO eviction."""

from __future__ import annotations

from dataclasses import dataclass
import sys
from threading import Lock, Timer
from time import monotonic
from typing import Any, Callable

from ..comparison.budgets import ComparisonLimits, ComparisonProcessError, require_size


@dataclass(frozen=True, slots=True)
class _Entry:
    result: dict[str, Any]
    cost: int
    expires_at: float


def comparison_footprint(result: dict[str, Any], limit: int) -> int:
    """Estimate retained Python objects without repeatedly counting shared values."""
    size = 0
    visited = set()
    pending = [iter((result,))]
    end = object()
    while pending:
        value = next(pending[-1], end)
        if value is end:
            pending.pop()
            continue
        identity = id(value)
        if identity in visited:
            continue
        visited.add(identity)
        size += sys.getsizeof(value)
        require_size(size, limit, "CACHE_BYTES_LIMIT")
        if isinstance(value, dict):
            pending.append(iter(value.keys()))
            pending.append(iter(value.values()))
        elif isinstance(value, (list, tuple)):
            pending.append(iter(value))
    return size


class ComparisonCache:
    def __init__(self, limits: ComparisonLimits, *, clock: Callable[[], float] = monotonic) -> None:
        self.limits = limits
        self._clock = clock
        self._lock = Lock()
        self._entries: dict[str, _Entry] = {}
        self._bytes = 0
        self._timer: Timer | None = None
        self._closed = False

    def _remove(self, key: str) -> None:
        self._bytes -= self._entries.pop(key).cost

    def _expire(self, now: float) -> None:
        while self._entries:
            first = next(iter(self._entries))
            if self._entries[first].expires_at > now:
                break
            self._remove(first)

    def _schedule(self, now: float) -> None:
        if self._timer is None and self._entries:
            first = next(iter(self._entries.values()))
            self._timer = Timer(max(0.0, first.expires_at - now), self._timer_expired)
            self._timer.daemon = True
            self._timer.start()

    def _timer_expired(self) -> None:
        with self._lock:
            self._timer = None
            now = self._clock()
            self._expire(now)
            self._schedule(now)

    def put(self, identifier: str, result: dict[str, Any], cost: int) -> None:
        require_size(cost, self.limits.cache_bytes, "CACHE_BYTES_LIMIT")
        with self._lock:
            if self._closed:
                raise ComparisonProcessError("COMPARISON_CANCELLED", "The operator session ended")
            now = self._clock()
            self._expire(now)
            if identifier in self._entries:
                self._remove(identifier)
            while (
                len(self._entries) >= self.limits.cache_count
                or self._bytes + cost > self.limits.cache_bytes
            ):
                self._remove(next(iter(self._entries)))
            self._entries[identifier] = _Entry(result, cost, now + self.limits.cache_seconds)
            self._bytes += cost
            self._schedule(now)

    def get(self, identifier: str) -> dict[str, Any] | None:
        with self._lock:
            self._expire(self._clock())
            entry = self._entries.get(identifier)
            return entry.result if entry is not None else None

    def revoke(self) -> None:
        with self._lock:
            self._closed = True
            self._entries.clear()
            self._bytes = 0
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None
