"""Bezier edge geometry for CanvasViewport (pure helpers — no Flet required)."""

from __future__ import annotations

NODE_W = 160.0
NODE_H = 64.0
PORT_R = 6.0
WORLD_W = 2400.0
WORLD_H = 1600.0


def port_anchors(
    *,
    x: float,
    y: float,
    width: float = NODE_W,
    height: float = NODE_H,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Return (output_xy, input_xy) for a node at (x, y)."""
    mid_y = y + height / 2
    return (x + width, mid_y), (x, mid_y)


def cubic_edge_points(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Four points: start, control1, control2, end (horizontal cubic)."""
    dx = max(40.0, abs(x1 - x0) * 0.45)
    return (x0, y0), (x0 + dx, y0), (x1 - dx, y1), (x1, y1)
