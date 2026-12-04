"""Domain graph model — JSON round-trip and depth rules (Plan 002 Milestone 2 / 3a)."""

from __future__ import annotations

import pytest

from modeloom.domain.graph import (
    GraphDocument,
    GraphValidationError,
    PortType,
    connect,
    graph_from_dict,
    graph_to_dict,
)


def test_empty_graph_round_trips() -> None:
    g = GraphDocument(id="g1", name="Empty")
    data = graph_to_dict(g)
    restored = graph_from_dict(data)
    assert restored.id == "g1"
    assert restored.name == "Empty"
    assert restored.nodes == {}
    assert restored.edges == []


def test_node_edge_round_trip_and_port_types() -> None:
    g = GraphDocument(id="g1", name="Tiny")
    g.add_node(
        id="a",
        type_id="load_data",
        title="Load",
        outputs={"out": PortType.DATASET},
    )
    g.add_node(
        id="b",
        type_id="train",
        title="Train",
        inputs={"data": PortType.DATASET},
        outputs={"model": PortType.MODEL},
    )
    connect(g, "a", "out", "b", "data")
    restored = graph_from_dict(graph_to_dict(g))
    assert set(restored.nodes) == {"a", "b"}
    assert len(restored.edges) == 1
    assert restored.edges[0].source_node == "a"
    assert restored.edges[0].target_port == "data"


def test_incompatible_ports_rejected() -> None:
    g = GraphDocument(id="g1", name="Bad")
    g.add_node(id="a", type_id="x", title="A", outputs={"out": PortType.MODEL})
    g.add_node(id="b", type_id="y", title="B", inputs={"in": PortType.DATASET})
    with pytest.raises(GraphValidationError):
        connect(g, "a", "out", "b", "in")


def test_depth_cap_two() -> None:
    """Root → sub1 → sub2 → sub3 is depth 3 and must fail (max 2)."""
    g = GraphDocument(id="root", name="Root")
    g.add_node(
        id="c1",
        type_id="compound",
        title="L1",
        compound=True,
        subgraph_id="sub1",
    )
    sub1 = GraphDocument(id="sub1", name="Sub1", parent_id="root")
    sub1.add_node(
        id="c2",
        type_id="compound",
        title="L2",
        compound=True,
        subgraph_id="sub2",
    )
    sub2 = GraphDocument(id="sub2", name="Sub2", parent_id="sub1")
    sub2.add_node(
        id="c3",
        type_id="compound",
        title="L3",
        compound=True,
        subgraph_id="sub3",
    )
    sub3 = GraphDocument(id="sub3", name="Sub3", parent_id="sub2")
    sub2.subgraphs["sub3"] = sub3
    sub1.subgraphs["sub2"] = sub2
    g.subgraphs["sub1"] = sub1
    with pytest.raises(GraphValidationError, match="depth"):
        g.validate()
