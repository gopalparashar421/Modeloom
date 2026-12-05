"""Postgres adapter row mapping + optional live round-trip."""

from __future__ import annotations

import json
import os

import pytest

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.postgres_adapter import (
    PostgresPersistence,
    pipeline_params,
    project_from_row,
    project_meta_params,
    project_to_params,
)


def test_project_pipeline_param_mapping() -> None:
    project = ProjectRecord(
        id="proj-1",
        name="Demo",
        is_demo=True,
        graph=GraphDocument(id="g1", name="Pipeline"),
    )
    assert project_meta_params(project) == ("proj-1", "Demo", True)
    pipe_id, proj_id, pipe_name, graph_payload = pipeline_params(project)
    assert pipe_id == "g1"
    assert proj_id == "proj-1"
    assert pipe_name == "Pipeline"
    assert json.loads(graph_payload)["id"] == "g1"

    # Compat helper still exposes meta + graph JSON for older call sites.
    params = project_to_params(project)
    assert params[:3] == ("proj-1", "Demo", True)

    restored = project_from_row(
        {
            "id": "proj-1",
            "name": "Demo",
            "is_demo": True,
            "graph": json.loads(graph_payload),
        }
    )
    assert restored == project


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
    finally:
        store.close()
