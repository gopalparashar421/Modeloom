"""Canvas placement helpers for newly added nodes (Plan 011 Phase A)."""

from __future__ import annotations

from typing import Protocol

DEFAULT_ORIGIN_X = 200.0
DEFAULT_ORIGIN_Y = 200.0
DEFAULT_OFFSET_X = 10.0
DEFAULT_OFFSET_Y = 10.0


class _HasXY(Protocol):
    x: float
    y: float


def next_node_position(
    nodes: list[_HasXY],
    *,
    origin: tuple[float, float] = (DEFAULT_ORIGIN_X, DEFAULT_ORIGIN_Y),
    dx: float = DEFAULT_OFFSET_X,
    dy: float = DEFAULT_OFFSET_Y,
) -> tuple[float, float]:
    """Return origin when empty; otherwise last node + (dx, dy)."""
    if not nodes:
        return origin
    last = nodes[-1]
    return (float(last.x) + dx, float(last.y) + dy)
