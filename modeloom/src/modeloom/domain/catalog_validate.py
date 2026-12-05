"""Validate graph documents against the frozen node catalog."""

from __future__ import annotations

from modeloom.domain.catalog import NodeTypeDef
from modeloom.domain.graph import GraphDocument, GraphValidationError


def validate_graph_against_catalog(
    graph: GraphDocument,
    catalog: dict[str, NodeTypeDef],
) -> None:
    """Raise GraphValidationError if any node/param/port drifts from catalog."""
    _validate_level(graph, catalog)
    for sg in graph.subgraphs.values():
        validate_graph_against_catalog(sg, catalog)


def _validate_level(graph: GraphDocument, catalog: dict[str, NodeTypeDef]) -> None:
    for node in graph.nodes.values():
        if node.type_id not in catalog:
            raise GraphValidationError(f"unknown type_id {node.type_id!r}")
        typedef = catalog[node.type_id]
        if node.compound != typedef.compound:
            raise GraphValidationError(f"{node.id}: compound flag mismatch for {node.type_id}")
        for port, ptype in node.inputs.items():
            if port not in typedef.inputs:
                raise GraphValidationError(f"{node.id}: unknown input port {port}")
            if ptype != typedef.inputs[port]:
                raise GraphValidationError(
                    f"{node.id}: input {port} type {ptype} != catalog {typedef.inputs[port]}"
                )
        for port, ptype in node.outputs.items():
            if port not in typedef.outputs:
                raise GraphValidationError(f"{node.id}: unknown output port {port}")
            if ptype != typedef.outputs[port]:
                raise GraphValidationError(
                    f"{node.id}: output {port} type {ptype} != catalog {typedef.outputs[port]}"
                )
        allowed = {p.name for p in typedef.params}
        for key in node.params:
            if key not in allowed:
                raise GraphValidationError(f"{node.id}: unknown param {key}")
