"""New Project → persist empty graph → StudioSession (Plan 006 M1)."""

from __future__ import annotations

from modeloom.application.create_project import create_empty_project
from modeloom.application.studio_session import StudioSession
from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import seed_demo_universe


def test_create_empty_project_persists_and_returns_session() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    before = {p.id for p in store.list_projects()}
    session = create_empty_project(store, name="Scratch Pipeline")
    assert isinstance(session, StudioSession)
    assert session.project_id not in before
    assert session.project_id.startswith("proj-")
    project = store.get_project(session.project_id)
    assert project is not None
    assert project.name == "Scratch Pipeline"
    assert project.is_demo is False
    assert project.graph.nodes == {}
    project.graph.validate()


def test_create_empty_project_default_name() -> None:
    store = InMemoryPersistence()
    session = create_empty_project(store)
    project = store.get_project(session.project_id)
    assert project is not None
    assert "Project" in project.name or project.name
