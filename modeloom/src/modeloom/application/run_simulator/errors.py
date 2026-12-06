"""Simulator-layer errors (AGENTS taxonomy: StubServiceError)."""

from __future__ import annotations


class StubServiceError(RuntimeError):
    """Simulated executor fault — stands in for future ExecutionError."""
