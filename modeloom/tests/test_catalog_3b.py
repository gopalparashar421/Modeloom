"""Catalog 3b freeze - starter inventory + skeleton graphs (Plan 002 M5)."""

from __future__ import annotations

import pytest

from modeloom.domain.catalog import NODE_CATALOG, ParamSchema, required_starter_type_ids
from modeloom.domain.catalog_validate import validate_graph_against_catalog
from modeloom.domain.template_skeletons import (
    SKLEARN_SKELETON,
    TORCH_SKELETON,
    TORCHRL_SKELETON,
    all_skeletons,
)

REQUIRED_TYPES = {
    # shared
    "loop_boundary",
    "custom_python",
    # ml
    "load_sklearn_dataset",
    "preprocess_sklearn",
    "train_sklearn",
    "fit_estimator",
    "evaluate_sklearn",
    "save_model_joblib",
    # dl
    "load_torch_dataset",
    "torch_module",
    "train_torch",
    "torch_dataloader_step",
    "torch_forward",
    "torch_loss",
    "torch_backward",
    "torch_optimizer_step",
    "evaluate_torch",
    "save_torch_checkpoint",
    # rl
    "gymnasium_env",
    "torchrl_agent",
    "env_reset_step",
    "policy_act",
    "replay_buffer",
    "torchrl_update",
    "evaluate_policy",
}


def test_required_starter_types_present_in_catalog() -> None:
    assert required_starter_type_ids() == REQUIRED_TYPES
    missing = REQUIRED_TYPES - set(NODE_CATALOG)
    assert not missing, f"missing catalog types: {sorted(missing)}"


def test_every_param_has_help_and_api_mapping() -> None:
    for type_id, node in NODE_CATALOG.items():
        for p in node.params:
            assert isinstance(p, ParamSchema)
            assert p.help, f"{type_id}.{p.name} missing help"
            assert p.api_mapping, f"{type_id}.{p.name} missing api_mapping"
            if p.param_type == "enum":
                assert p.choices, f"{type_id}.{p.name} enum needs choices"


def test_param_types_are_frozen_widget_keys() -> None:
    allowed = {"string", "int", "float", "bool", "enum", "path", "code"}
    for type_id, node in NODE_CATALOG.items():
        for p in node.params:
            assert p.param_type in allowed, f"{type_id}.{p.name} type {p.param_type}"


@pytest.mark.parametrize("skeleton", all_skeletons(), ids=lambda g: g.id)
def test_skeleton_validates_domain_and_catalog(skeleton) -> None:
    skeleton.validate()
    validate_graph_against_catalog(skeleton, NODE_CATALOG)


def test_three_skeletons_exported() -> None:
    assert {SKLEARN_SKELETON.id, TORCH_SKELETON.id, TORCHRL_SKELETON.id} == {
        "tmpl-sklearn-iris",
        "tmpl-torch-mnist",
        "tmpl-torchrl-cartpole",
    }
