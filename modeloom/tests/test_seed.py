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
    assert store.get_project(DEMO_PROJECT_ID) is not None
    assert len(store.list_datasets(DEMO_PROJECT_ID)) == 1
    assert len(store.list_runs(DEMO_PROJECT_ID)) == 1
    assert len(store.list_models(DEMO_PROJECT_ID)) == 1
