"""Starter template registry — metadata + validated graph builders."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.catalog_validate import validate_graph_against_catalog
from modeloom.domain.graph import GraphDocument
from modeloom.domain.templates.builders import (
    build_sklearn_template,
    build_torch_template,
    build_torchrl_template,
)


@dataclass(frozen=True, slots=True)
class StarterTemplate:
    """Gallery card + persistence identity for one starter."""

    id: str
    title: str
    discipline: str  # ml | dl | rl
    project_id: str
    project_name: str
    description: str
    builder: Callable[[], GraphDocument]


_TEMPLATES: dict[str, StarterTemplate] = {
    "tmpl-sklearn-iris": StarterTemplate(
        id="tmpl-sklearn-iris",
        title="scikit-learn — Iris Classifier",
        discipline="ml",
        project_id="proj-tmpl-sklearn-iris",
        project_name="Starter — Iris Classifier",
        description="Load → preprocess → train → evaluate → save (RandomForest on Iris).",
        builder=build_sklearn_template,
    ),
    "tmpl-torch-mnist": StarterTemplate(
        id="tmpl-torch-mnist",
        title="PyTorch — MNIST",
        discipline="dl",
        project_id="proj-tmpl-torch-mnist",
        project_name="Starter — MNIST Classifier",
        description="Dataset → module → train (epoch loop) → evaluate → checkpoint.",
        builder=build_torch_template,
    ),
    "tmpl-torchrl-cartpole": StarterTemplate(
        id="tmpl-torchrl-cartpole",
        title="TorchRL — CartPole",
        discipline="rl",
        project_id="proj-tmpl-torchrl-cartpole",
        project_name="Starter — CartPole Agent",
        description="Env → agent (episode step) → evaluate policy.",
        builder=build_torchrl_template,
    ),
}

TEMPLATE_IDS: tuple[str, ...] = tuple(_TEMPLATES)


def list_templates() -> list[StarterTemplate]:
    return [_TEMPLATES[tid] for tid in TEMPLATE_IDS]


def get_template(template_id: str) -> StarterTemplate:
    try:
        return _TEMPLATES[template_id]
    except KeyError:
        raise KeyError(f"unknown starter template {template_id!r}") from None


def load_template_graph(template_id: str) -> GraphDocument:
    """Build a fresh graph document and validate against domain + catalog."""
    meta = get_template(template_id)
    graph = meta.builder()
    graph.validate()
    validate_graph_against_catalog(graph, NODE_CATALOG)
    return graph
