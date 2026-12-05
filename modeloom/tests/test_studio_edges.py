"""Edge path geometry for CanvasViewport (Plan 003 Task 1)."""

from __future__ import annotations

from modeloom.presentation.studio.edges import cubic_edge_points, port_anchors


def test_port_anchors_use_node_size() -> None:
    out_xy, in_xy = port_anchors(x=10, y=20, width=140, height=56)
    assert out_xy == (150.0, 48.0)
    assert in_xy == (10.0, 48.0)


def test_cubic_edge_points_returns_four_control_points() -> None:
    pts = cubic_edge_points(0.0, 0.0, 100.0, 40.0)
    assert len(pts) == 4
    assert pts[0] == (0.0, 0.0)
    assert pts[3] == (100.0, 40.0)
