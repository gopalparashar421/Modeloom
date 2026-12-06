"""Studio session mutations used by Plan 008 commands."""

from __future__ import annotations

import pytest

from modeloom.application.studio_session import StudioSession, StudioSessionError
from modeloom.domain.graph import GraphDocument, PortType, connect


def _g() -> GraphDocument:
    g = GraphDocument(id="g", name="G")
    a = g.add_node(
        id="a",
        type_id="placeholder",
        title="A",
        outputs={"out": PortType.DATASET},
    )
    b = g.add_node(
        id="b",
        type_id="placeholder",
        title="B",
        inputs={"in": PortType.DATASET},
    )
    a.x = 0.0
    a.y = 0.0
    b.x = 100.0
    b.y = 0.0
    connect(g, "a", "out", "b", "in")
    return g


def test_duplicate_node_increments_and_offsets() -> None:
    session = StudioSession(project_id="p", graph=_g())
    before = len(session.current_graph.nodes)
    clone = session.duplicate_node("a")
    assert len(session.current_graph.nodes) == before + 1
    assert clone.title == "A copy"
    assert clone.x == 40.0
    assert session.can_undo is True


def test_disconnect_port_removes_edges() -> None:
    session = StudioSession(project_id="p", graph=_g())
    assert len(session.current_graph.edges) == 1
    removed = session.disconnect_port("a", "out")
    assert removed == 1
    assert session.current_graph.edges == []
    with pytest.raises(StudioSessionError):
        session.disconnect_port("a", "out")


def test_toggle_and_rename() -> None:
    session = StudioSession(project_id="p", graph=_g())
    assert session.toggle_node_enabled("a") is False
    assert session.current_graph.nodes["a"].params["_enabled"] is False
    session.rename_node("a", "Alpha")
    assert session.current_graph.nodes["a"].title == "Alpha"
