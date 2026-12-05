"""Studio session state — selection, levels, undo, dirty (Plan 003)."""

from __future__ import annotations

import pytest

from modeloom.application.studio_session import StudioSession, StudioSessionError
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.graph import GraphDocument, PortType, connect


def _root_with_compound() -> GraphDocument:
    root = GraphDocument(id="root", name="Pipeline")
    root.add_node(
        id="load",
        type_id="placeholder",
        title="Load",
        outputs={"out": PortType.DATASET},
        params={},
    )
    train = root.add_node(
        id="train",
        type_id="placeholder",
        title="Train",
        inputs={"in": PortType.DATASET},
        outputs={"out": PortType.MODEL},
        compound=True,
        subgraph_id="sg-train",
    )
    train.x = 200.0
    train.y = 80.0
    root.nodes["load"].x = 40.0
    root.nodes["load"].y = 80.0
    connect(root, "load", "out", "train", "in")

    inner = GraphDocument(id="sg-train", name="Train", parent_id="root")
    inner.add_node(
        id="fit",
        type_id="placeholder",
        title="Fit",
        inputs={"in": PortType.DATASET},
        outputs={"out": PortType.MODEL},
    )
    inner.nodes["fit"].x = 60.0
    inner.nodes["fit"].y = 40.0
    root.subgraphs["sg-train"] = inner
    return root


def test_select_node_publishes_selected_node_id() -> None:
    session = StudioSession(project_id="p1", graph=_root_with_compound())
    assert session.selected_node_id is None
    session.select_node("train")
    assert session.selected_node_id == "train"
    session.select_node(None)
    assert session.selected_node_id is None


def test_move_node_marks_dirty_and_undo_restores() -> None:
    session = StudioSession(project_id="p1", graph=_root_with_compound())
    assert session.dirty is False
    session.move_node("load", 100.0, 120.0)
    assert session.current_graph.nodes["load"].x == 100.0
    assert session.current_graph.nodes["load"].y == 120.0
    assert session.dirty is True
    session.undo()
    assert session.current_graph.nodes["load"].x == 40.0
    assert session.current_graph.nodes["load"].y == 80.0
    session.redo()
    assert session.current_graph.nodes["load"].x == 100.0


def test_connect_rejects_incompatible_ports() -> None:
    g = GraphDocument(id="g", name="G")
    g.add_node(id="a", type_id="placeholder", title="A", outputs={"out": PortType.MODEL})
    g.add_node(id="b", type_id="placeholder", title="B", inputs={"in": PortType.DATASET})
    session = StudioSession(project_id="p1", graph=g)
    with pytest.raises(StudioSessionError):
        session.connect_ports("a", "out", "b", "in")
    assert session.current_graph.edges == []


def test_connect_and_delete_are_undoable() -> None:
    session = StudioSession(project_id="p1", graph=_root_with_compound())
    # Remove existing seed edge then reconnect.
    session.select_edge(session.current_graph.edges[0].id)
    session.delete_selection()
    assert session.current_graph.edges == []
    session.connect_ports("load", "out", "train", "in")
    assert len(session.current_graph.edges) == 1
    session.undo()
    assert session.current_graph.edges == []


def test_expand_compound_updates_breadcrumb_and_restores_viewport() -> None:
    session = StudioSession(project_id="p1", graph=_root_with_compound())
    session.set_viewport(scale=1.5, offset_x=10.0, offset_y=20.0)
    session.expand_node("train")
    assert session.breadcrumb == ["Pipeline", "Train"]
    assert session.current_graph.id == "sg-train"
    assert "fit" in session.current_graph.nodes
    session.set_viewport(scale=0.8, offset_x=0.0, offset_y=0.0)
    session.collapse_to_parent()
    assert session.breadcrumb == ["Pipeline"]
    assert session.current_graph.id == "root"
    vp = session.viewport
    assert vp.scale == 1.5
    assert vp.offset_x == 10.0
    assert vp.offset_y == 20.0


def test_expand_refuses_beyond_depth_two() -> None:
    root = _root_with_compound()
    deep = GraphDocument(id="sg-deep", name="Deep", parent_id="sg-train")
    deep.add_node(
        id="deeper",
        type_id="placeholder",
        title="Deeper",
        compound=True,
        subgraph_id="sg-too-deep",
    )
    too_deep = GraphDocument(id="sg-too-deep", name="TooDeep", parent_id="sg-deep")
    too_deep.add_node(id="leaf", type_id="placeholder", title="Leaf")
    inner = root.subgraphs["sg-train"]
    compound = inner.add_node(
        id="inner-compound",
        type_id="placeholder",
        title="Inner",
        compound=True,
        subgraph_id="sg-deep",
    )
    compound.x = 10.0
    compound.y = 10.0
    root.subgraphs["sg-deep"] = deep
    root.subgraphs["sg-too-deep"] = too_deep
    inner.subgraphs["sg-deep"] = deep
    deep.subgraphs["sg-too-deep"] = too_deep

    session = StudioSession(project_id="p1", graph=root)
    session.expand_node("train")
    session.expand_node("inner-compound")
    assert session.navigation_depth() == 2
    with pytest.raises(StudioSessionError, match="depth"):
        session.expand_node("deeper")


def test_add_node_from_stub_catalog() -> None:
    session = StudioSession(project_id="p1", graph=GraphDocument(id="g", name="Empty"))
    node = session.add_node_from_catalog("placeholder", x=50.0, y=60.0)
    assert node.type_id == "placeholder"
    assert node.x == 50.0
    assert node.y == 60.0
    assert node.id in session.current_graph.nodes
    assert NODE_CATALOG["placeholder"].title == node.title
    assert session.dirty is True


def test_mark_saved_clears_dirty() -> None:
    session = StudioSession(project_id="p1", graph=_root_with_compound())
    session.move_node("load", 1.0, 1.0)
    assert session.dirty is True
    session.mark_saved()
    assert session.dirty is False
