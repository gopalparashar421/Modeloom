"""Seed universe idempotency."""

from __future__ import annotations

from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import (
    DEMO_PROJECT_ID,
    seed_demo_universe,
)


def test_seed_idempotent() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    seed_demo_universe(store)
    assert len(store.list_projects()) == 1
    project = store.get_project(DEMO_PROJECT_ID)
    assert project is not None
    assert "train" in project.graph.nodes
    assert project.graph.nodes["train"].compound is True
    assert len(project.graph.edges) >= 5
    assert len(store.list_datasets(DEMO_PROJECT_ID)) == 1
    assert len(store.list_runs(DEMO_PROJECT_ID)) == 1
    assert len(store.list_models(DEMO_PROJECT_ID)) == 1
