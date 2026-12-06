"""Persistence-layer errors (AGENTS taxonomy: PersistenceError)."""

from __future__ import annotations


class PersistenceError(RuntimeError):
    """Durable-store failure: missing FK target, unavailable backend, etc."""
