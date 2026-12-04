"""Graph algorithms — NetworkX (adopted Plan 002 Milestone 2)."""

from __future__ import annotations

import networkx as nx

from modeloom.domain.graph import GraphDocument


def graph_has_cycle(graph: GraphDocument) -> bool:
    g = nx.DiGraph()
    g.add_nodes_from(graph.nodes.keys())
    g.add_edges_from((e.source_node, e.target_node) for e in graph.edges)
    return not nx.is_directed_acyclic_graph(g)
