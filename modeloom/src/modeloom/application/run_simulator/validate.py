"""Validate-before-run — reuses domain validators (no parallel wording)."""

from __future__ import annotations

from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.catalog_validate import validate_graph_against_catalog
from modeloom.domain.graph import GraphDocument


def validate_graph_for_run(graph: GraphDocument) -> None:
    """Raise GraphValidationError with existing domain/catalog messages."""
    graph.validate()
    validate_graph_against_catalog(graph, NODE_CATALOG)
