"""Pick a Registry-facing params summary from a graph (Plan 007 review)."""

from __future__ import annotations

from typing import Any

from modeloom.domain.graph import GraphDocument

# Prefer trainer / fit nodes over load/prep for lineage summaries.
_PREFERRED_TYPE_IDS = frozenset(
    {
        "train_sklearn",
        "fit_estimator",
        "train_torch",
        "train_torchrl",
    }
)


def params_summary_from_graph(graph: GraphDocument) -> dict[str, Any]:
    """Return params from the best-effort training node (root, then subgraphs)."""
    hit = _scan_level(graph)
    if hit is not None:
        return hit
    for sg in graph.subgraphs.values():
        nested = params_summary_from_graph(sg)
        if nested:
            return nested
    return {}


def _scan_level(graph: GraphDocument) -> dict[str, Any] | None:
    preferred: dict[str, Any] | None = None
    fallback: dict[str, Any] | None = None
    for node in graph.nodes.values():
        if not node.params:
            continue
        if fallback is None:
            fallback = dict(node.params)
        if (
            node.type_id in _PREFERRED_TYPE_IDS
            or "train" in node.type_id
            or node.type_id.startswith("fit_")
        ):
            preferred = dict(node.params)
            break
    return preferred if preferred is not None else fallback
