"""Canonical graph document — JSON-serializable; depth ≤ 2."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class GraphValidationError(Exception):
    """Invalid wiring, depth, or port types."""


class PortType(StrEnum):
    DATASET = "dataset"
    FEATURES = "features"
    MODEL = "model"
    METRICS = "metrics"
    TENSOR = "tensor"
    ENV = "env"
    TRANSITION = "transition"
    ANY = "any"


class PortDef(BaseModel):
    name: str
    port_type: PortType


class GraphNode(BaseModel):
    id: str
    type_id: str
    title: str
    inputs: dict[str, PortType] = Field(default_factory=dict)
    outputs: dict[str, PortType] = Field(default_factory=dict)
    params: dict[str, Any] = Field(default_factory=dict)
    compound: bool = False
    subgraph_id: str | None = None
    # View/session positions stay separable later; optional for round-trip of drafts.
    x: float | None = None
    y: float | None = None


class GraphEdge(BaseModel):
    id: str
    source_node: str
    source_port: str
    target_node: str
    target_port: str


class GraphDocument(BaseModel):
    id: str
    name: str
    parent_id: str | None = None
    nodes: dict[str, GraphNode] = Field(default_factory=dict)
    edges: list[GraphEdge] = Field(default_factory=list)
    subgraphs: dict[str, GraphDocument] = Field(default_factory=dict)

    def add_node(
        self,
        *,
        id: str,
        type_id: str,
        title: str,
        inputs: dict[str, PortType] | None = None,
        outputs: dict[str, PortType] | None = None,
        compound: bool = False,
        subgraph_id: str | None = None,
        params: dict[str, Any] | None = None,
    ) -> GraphNode:
        node = GraphNode(
            id=id,
            type_id=type_id,
            title=title,
            inputs=inputs or {},
            outputs=outputs or {},
            compound=compound,
            subgraph_id=subgraph_id,
            params=params or {},
        )
        self.nodes[id] = node
        return node

    def depth(self) -> int:
        """0 = root level only; each nested subgraph reference adds one."""
        if not self.subgraphs:
            return 0
        return 1 + max((sg.depth() for sg in self.subgraphs.values()), default=0)

    def validate(self) -> None:
        """Raise GraphValidationError if depth, cycle, or edge rules fail."""
        if self.depth() > 2:
            raise GraphValidationError("graph depth exceeds maximum of 2")
        # Lazy import avoids cycle with graph_analysis → GraphDocument.
        from modeloom.domain.graph_analysis import graph_has_cycle

        if graph_has_cycle(self):
            raise GraphValidationError("graph contains a cycle")
        for edge in self.edges:
            _assert_edge_ports(self, edge)
        for sg in self.subgraphs.values():
            sg.validate()


def _ports_compatible(source: PortType, target: PortType) -> bool:
    if source == PortType.ANY or target == PortType.ANY:
        return True
    return source == target


def _assert_edge_ports(graph: GraphDocument, edge: GraphEdge) -> None:
    if edge.source_node not in graph.nodes or edge.target_node not in graph.nodes:
        raise GraphValidationError(f"edge {edge.id} references missing node")
    src = graph.nodes[edge.source_node]
    tgt = graph.nodes[edge.target_node]
    if edge.source_port not in src.outputs:
        raise GraphValidationError(f"missing source port {edge.source_port}")
    if edge.target_port not in tgt.inputs:
        raise GraphValidationError(f"missing target port {edge.target_port}")
    if not _ports_compatible(src.outputs[edge.source_port], tgt.inputs[edge.target_port]):
        raise GraphValidationError(
            f"incompatible ports {src.outputs[edge.source_port]} → {tgt.inputs[edge.target_port]}"
        )


def connect(
    graph: GraphDocument,
    source_node: str,
    source_port: str,
    target_node: str,
    target_port: str,
) -> GraphEdge:
    edge = GraphEdge(
        id=f"{source_node}.{source_port}->{target_node}.{target_port}",
        source_node=source_node,
        source_port=source_port,
        target_node=target_node,
        target_port=target_port,
    )
    _assert_edge_ports(graph, edge)
    graph.edges.append(edge)
    from modeloom.domain.graph_analysis import graph_has_cycle

    if graph_has_cycle(graph):
        graph.edges.pop()
        raise GraphValidationError("graph contains a cycle")
    return edge


def graph_to_dict(graph: GraphDocument) -> dict[str, Any]:
    return graph.model_dump(mode="json")


def graph_from_dict(data: dict[str, Any]) -> GraphDocument:
    return GraphDocument.model_validate(data)
