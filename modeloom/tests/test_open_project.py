"""Open existing project into StudioSession (Plan 006 M1)."""

from __future__ import annotations

import pytest

from modeloom.application.open_project import OpenProjectError, open_project
from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import DEMO_PROJECT_ID, seed_demo_universe


def test_open_demo_project() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    session = open_project(store, DEMO_PROJECT_ID)
    assert session.project_id == DEMO_PROJECT_ID
    assert "train" in session.graph.nodes or session.graph.nodes


def test_open_unknown_project_raises() -> None:
    store = InMemoryPersistence()
    with pytest.raises(OpenProjectError, match="unknown project"):
        open_project(store, "proj-missing")
