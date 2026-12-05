"""Hand-written View Python snippets per template level (Plan 005 Task 5)."""

from __future__ import annotations

import pytest

from modeloom.application.code_preview import preview_python
from modeloom.domain.templates import load_template_graph


@pytest.mark.parametrize(
    ("template_id", "inner_level", "root_needles", "inner_needles"),
    [
        (
            "tmpl-sklearn-iris",
            "Train",
            ("load_iris", "RandomForestClassifier", "joblib"),
            ("fit", "RandomForestClassifier"),
        ),
        (
            "tmpl-torch-mnist",
            "Train",
            ("MNIST", "torch", "Sequential"),
            ("epoch", "backward", "optimizer"),
        ),
        (
            "tmpl-torchrl-cartpole",
            "Agent",
            ("gymnasium", "CartPole"),
            ("episode", "env.reset", "buffer"),
        ),
    ],
)
def test_snippets_match_graph_levels(
    template_id: str,
    inner_level: str,
    root_needles: tuple[str, ...],
    inner_needles: tuple[str, ...],
) -> None:
    graph = load_template_graph(template_id)
    root = preview_python(graph.id, level=graph.name, at_root=True)
    inner = preview_python(graph.id, level=inner_level)
    assert root != inner
    for needle in root_needles:
        assert needle.lower() in root.lower()
    for needle in inner_needles:
        assert needle.lower() in inner.lower()
    assert "not available" not in root.lower()
    assert "stub until" not in root.lower()
