"""Open starter template → persist project → StudioSession (Plan 005 Task 5)."""

from __future__ import annotations

from modeloom.application.open_template import open_template
from modeloom.application.studio_session import StudioSession
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.catalog_validate import validate_graph_against_catalog
from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import DEMO_DATASET_ID, seed_demo_universe


def test_open_sklearn_template_creates_project_and_session() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    session = open_template(store, "tmpl-sklearn-iris")
    assert isinstance(session, StudioSession)
    assert session.project_id == "proj-tmpl-sklearn-iris"
    project = store.get_project(session.project_id)
    assert project is not None
    assert project.name
    assert "train" in project.graph.nodes
    project.graph.validate()
    validate_graph_against_catalog(project.graph, NODE_CATALOG)
    # Editable copy — not the frozen demo project id.
    assert session.project_id != "proj-demo-iris"
    # Seed universe dataset id remains the shared reference.
    assert store.get_project("proj-demo-iris") is not None
    assert any(d.id == DEMO_DATASET_ID for d in store.list_datasets("proj-demo-iris"))


def test_open_template_is_idempotent() -> None:
    store = InMemoryPersistence()
    first = open_template(store, "tmpl-torch-mnist")
    first.graph.nodes["load"].params["dataset_name"] = "FashionMNIST"
    store.save_project(
        store.get_project(first.project_id).model_copy(
            update={"graph": first.graph},
        )
    )
    second = open_template(store, "tmpl-torch-mnist")
    assert second.project_id == first.project_id
    assert second.graph.nodes["load"].params["dataset_name"] == "FashionMNIST"
    assert len([p for p in store.list_projects() if p.id == first.project_id]) == 1


def test_open_all_three_templates() -> None:
    store = InMemoryPersistence()
    ids = []
    for tid in ("tmpl-sklearn-iris", "tmpl-torch-mnist", "tmpl-torchrl-cartpole"):
        session = open_template(store, tid)
        ids.append(session.project_id)
        assert session.navigation_depth() == 0
    assert len(set(ids)) == 3
    assert len(store.list_projects()) == 3


def test_opened_template_expands_compound() -> None:
    store = InMemoryPersistence()
    session = open_template(store, "tmpl-torch-mnist")
    session.expand_node("train")
    assert session.navigation_depth() == 1
    assert session.breadcrumb[-1] == "Train"
    assert "loop" in session.current_graph.nodes
    assert session.current_graph.nodes["loop"].params["loop_kind"] == "epoch"
