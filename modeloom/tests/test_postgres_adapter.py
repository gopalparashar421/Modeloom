"""Postgres adapter ORM mapping + optional live round-trip."""

from __future__ import annotations

import os

import pytest

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.postgres_adapter import (
    PostgresPersistence,
    default_pipeline_id,
    project_from_orm,
    project_orm_rows,
)
from modeloom.infrastructure.persistence.schema import Pipeline, Project


def test_project_orm_mapping_round_trip() -> None:
    project = ProjectRecord(
        id="proj-1",
        name="Demo",
        is_demo=True,
        graph=GraphDocument(id="g1", name="Pipeline"),
    )
    proj_row, pipe_row = project_orm_rows(project)
    assert isinstance(proj_row, Project)
    assert isinstance(pipe_row, Pipeline)
    assert proj_row.id == "proj-1"
    assert proj_row.name == "Demo"
    assert proj_row.is_demo is True
    assert pipe_row.id == "g1"
    assert pipe_row.project_id == "proj-1"
    assert pipe_row.name == "Pipeline"
    assert pipe_row.graph["id"] == "g1"

    restored = project_from_orm(proj_row, pipe_row)
    assert restored == project


def test_default_pipeline_id_when_graph_id_empty() -> None:
    project = ProjectRecord(
        id="proj-2",
        name="Empty Graph Id",
        graph=GraphDocument(id="", name="Main"),
    )
    _proj, pipe = project_orm_rows(project)
    assert pipe.id == default_pipeline_id("proj-2")


@pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"),
    reason="DATABASE_URL not set — compose smoke only",
)
def test_postgres_project_round_trip_live() -> None:
    store = PostgresPersistence.from_env()
    try:
        project = ProjectRecord(
            id="test-live-proj",
            name="Live Round Trip",
            is_demo=False,
            graph=GraphDocument(id="g-live", name="Live"),
        )
        store.save_project(project)
        loaded = store.get_project("test-live-proj")
        assert loaded is not None
        assert loaded.name == "Live Round Trip"
        assert loaded.graph.id == "g-live"
        listed = {p.id: p for p in store.list_projects()}
        assert "test-live-proj" in listed
        assert listed["test-live-proj"].graph.id == "g-live"
    finally:
        store.close()


def test_postgres_persistence_exposes_app_state_api() -> None:
    """Regression: ORM rewrite must keep PersistencePort app_state methods."""
    assert callable(getattr(PostgresPersistence, "get_app_state", None))
    assert callable(getattr(PostgresPersistence, "set_app_state", None))


@pytest.mark.skipif(
    not os.environ.get("DATABASE_URL"),
    reason="DATABASE_URL not set — compose smoke only",
)
def test_postgres_app_state_round_trip_live() -> None:
    store = PostgresPersistence.from_env()
    try:
        store.set_app_state("settings.general", {"confirm_before_delete": False})
        assert store.get_app_state("settings.general") == {"confirm_before_delete": False}
        assert store.get_app_state("settings.pack_install_state") == {}
    finally:
        store.close()
