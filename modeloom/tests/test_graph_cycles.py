"""Cycle detection via NetworkX (Plan 002 NetworkX decision: adopt)."""

from __future__ import annotations

from modeloom.domain.graph import GraphDocument, PortType, connect
from modeloom.domain.graph_analysis import graph_has_cycle


def test_acyclic_graph() -> None:
    g = GraphDocument(id="g", name="A")
    g.add_node(id="a", type_id="t", title="A", outputs={"o": PortType.ANY})
    g.add_node(
        id="b",
        type_id="t",
        title="B",
        inputs={"i": PortType.ANY},
        outputs={"o": PortType.ANY},
    )
    connect(g, "a", "o", "b", "i")
    assert graph_has_cycle(g) is False


def test_cyclic_graph() -> None:
    g = GraphDocument(id="g", name="Cycle")
    g.add_node(
        id="a",
        type_id="t",
        title="A",
        inputs={"i": PortType.ANY},
        outputs={"o": PortType.ANY},
    )
    g.add_node(
        id="b",
        type_id="t",
        title="B",
        inputs={"i": PortType.ANY},
        outputs={"o": PortType.ANY},
    )
    connect(g, "a", "o", "b", "i")
    connect(g, "b", "o", "a", "i")
    assert graph_has_cycle(g) is True
