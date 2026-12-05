"""Cycle detection via NetworkX (Plan 002 NetworkX decision: adopt)."""

from __future__ import annotations

import pytest

from modeloom.domain.graph import GraphDocument, GraphEdge, GraphValidationError, PortType, connect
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


def test_connect_rejects_cycle() -> None:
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
    with pytest.raises(GraphValidationError, match="cycle"):
        connect(g, "b", "o", "a", "i")
    assert len(g.edges) == 1


def test_validate_detects_manually_added_cycle() -> None:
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
    g.edges.append(
        GraphEdge(id="a.o->b.i", source_node="a", source_port="o", target_node="b", target_port="i")
    )
    g.edges.append(
        GraphEdge(id="b.o->a.i", source_node="b", source_port="o", target_node="a", target_port="i")
    )
    assert graph_has_cycle(g) is True
    with pytest.raises(GraphValidationError, match="cycle"):
        g.validate()
