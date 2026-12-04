"""In-memory persistence adapter (tests only — ADR-007)."""

from __future__ import annotations

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence import InMemoryPersistence, ProjectRecord


def test_project_round_trip() -> None:
    store = InMemoryPersistence()
    project = ProjectRecord(
        id="proj-demo",
        name="Demo Project",
        is_demo=True,
        graph=GraphDocument(id="g1", name="Pipeline"),
    )
    store.save_project(project)
    loaded = store.get_project("proj-demo")
    assert loaded is not None
    assert loaded.name == "Demo Project"
    assert loaded.graph.id == "g1"


def test_list_projects() -> None:
    store = InMemoryPersistence()
    store.save_project(ProjectRecord(id="a", name="A", graph=GraphDocument(id="g", name="G")))
    store.save_project(ProjectRecord(id="b", name="B", graph=GraphDocument(id="g2", name="G2")))
    assert {p.id for p in store.list_projects()} == {"a", "b"}
