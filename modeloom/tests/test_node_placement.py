"""New-node placement offset (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.application.studio_session import StudioSession
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.graph import GraphDocument
from modeloom.presentation.studio.placement import next_node_position


def test_next_node_position_origin_when_empty() -> None:
    assert next_node_position([]) == (200.0, 200.0)


def test_next_node_position_offsets_from_last_node() -> None:
    class _N:
        def __init__(self, x: float, y: float) -> None:
            self.x = x
            self.y = y

    assert next_node_position([_N(200.0, 200.0)]) == (240.0, 240.0)
    assert next_node_position([_N(200.0, 200.0), _N(240.0, 240.0)]) == (280.0, 280.0)


def test_add_node_from_catalog_auto_offsets_without_xy() -> None:
    session = StudioSession(
        project_id="p",
        graph=GraphDocument(id="g", name="test"),
    )
    type_id = next(iter(NODE_CATALOG))
    a = session.add_node_from_catalog(type_id)
    b = session.add_node_from_catalog(type_id)
    assert (b.x, b.y) != (a.x, a.y)
    assert (b.x, b.y) == (a.x + 40.0, a.y + 40.0)
