"""params_summary_from_graph prefers trainer nodes."""

from __future__ import annotations

from modeloom.application.params_summary import params_summary_from_graph
from modeloom.domain.templates.registry import load_template_graph


def test_sklearn_template_prefers_train_node_params() -> None:
    graph = load_template_graph("tmpl-sklearn-iris")
    summary = params_summary_from_graph(graph)
    assert "estimator" in summary or "n_estimators" in summary
    # Not the load node's dataset_name-only summary
    assert summary != {"dataset_name": graph.nodes["load"].params.get("dataset_name")}
