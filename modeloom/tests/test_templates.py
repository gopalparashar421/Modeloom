"""Starter template documents + catalog honesty (Plan 005 Tasks 2-4)."""

from __future__ import annotations

import pytest

from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.catalog_validate import validate_graph_against_catalog
from modeloom.domain.templates import (
    TEMPLATE_IDS,
    get_template,
    list_templates,
    load_template_graph,
)


def test_three_starters_registered() -> None:
    metas = list_templates()
    assert (
        {m.id for m in metas}
        == set(TEMPLATE_IDS)
        == {
            "tmpl-sklearn-iris",
            "tmpl-torch-mnist",
            "tmpl-torchrl-cartpole",
        }
    )
    by_disc = {m.discipline for m in metas}
    assert by_disc == {"ml", "dl", "rl"}


@pytest.mark.parametrize(
    "template_id", ["tmpl-sklearn-iris", "tmpl-torch-mnist", "tmpl-torchrl-cartpole"]
)
def test_template_graph_validates_domain_and_catalog(template_id: str) -> None:
    graph = load_template_graph(template_id)
    graph.validate()
    validate_graph_against_catalog(graph, NODE_CATALOG)
    meta = get_template(template_id)
    assert graph.id == meta.id
    assert meta.project_id.startswith("proj-")


def test_sklearn_pipeline_and_train_expand() -> None:
    graph = load_template_graph("tmpl-sklearn-iris")
    assert [graph.nodes[n].type_id for n in ("load", "prep", "train", "eval", "save")] == [
        "load_sklearn_dataset",
        "preprocess_sklearn",
        "train_sklearn",
        "evaluate_sklearn",
        "save_model_joblib",
    ]
    assert graph.nodes["load"].params["dataset_name"] == "iris"
    assert graph.nodes["train"].params["estimator"] == "RandomForestClassifier"
    assert graph.nodes["train"].params["n_estimators"] == 100
    assert graph.nodes["train"].compound is True
    sg = graph.subgraphs[graph.nodes["train"].subgraph_id]
    assert "fit" in sg.nodes
    assert sg.nodes["fit"].type_id == "fit_estimator"
    assert sg.nodes["fit"].params["random_state"] == 42


def test_torch_train_expand_is_one_iteration_dag_with_loop_boundary() -> None:
    graph = load_template_graph("tmpl-torch-mnist")
    assert graph.nodes["load"].params["dataset_name"] == "MNIST"
    train = graph.nodes["train"]
    sg = graph.subgraphs[train.subgraph_id]
    assert sg.nodes["loop"].type_id == "loop_boundary"
    assert sg.nodes["loop"].params["loop_kind"] == "epoch"
    # Compute path is a DAG; loop_boundary is schematic (not required on edge path).
    ordered = [sg.nodes[n].type_id for n in ("batch", "fwd", "loss", "bwd", "opt")]
    assert ordered == [
        "torch_dataloader_step",
        "torch_forward",
        "torch_loss",
        "torch_backward",
        "torch_optimizer_step",
    ]
    sg.validate()


def test_torchrl_agent_expand_is_unrolled_episode_step() -> None:
    graph = load_template_graph("tmpl-torchrl-cartpole")
    assert graph.nodes["env"].params["env_id"] == "CartPole-v1"
    agent = graph.nodes["agent"]
    sg = graph.subgraphs[agent.subgraph_id]
    assert sg.nodes["loop"].params["loop_kind"] == "episode"
    assert [sg.nodes[n].type_id for n in ("step", "act", "buf", "upd")] == [
        "env_reset_step",
        "policy_act",
        "replay_buffer",
        "torchrl_update",
    ]
    sg.validate()


def test_unknown_template_raises() -> None:
    with pytest.raises(KeyError):
        get_template("tmpl-does-not-exist")


def test_catalog_validate_rejects_invalid_param_values() -> None:
    from modeloom.domain.graph import GraphValidationError
    from modeloom.domain.templates.builders import build_sklearn_template

    graph = build_sklearn_template()
    graph.nodes["train"].params["estimator"] = "NotARealEstimator"
    with pytest.raises(GraphValidationError, match="estimator"):
        validate_graph_against_catalog(graph, NODE_CATALOG)
