"""Postgres adapter row mapping + optional live round-trip."""

from __future__ import annotations

import json
import os

import pytest

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.postgres_adapter import (
    PostgresPersistence,
    project_from_row,
    project_to_params,
)


def test_project_row_round_trip_mapping() -> None:
    project = ProjectRecord(
        id="proj-1",
        name="Demo",
        is_demo=True,
        graph=GraphDocument(id="g1", name="Pipeline"),
    )
    params = project_to_params(project)
    assert params[0] == "proj-1"
    assert params[1] == "Demo"
    assert params[2] is True
    graph_payload = params[3]
    assert isinstance(graph_payload, str)
    assert json.loads(graph_payload)["id"] == "g1"

    row = {
        "id": params[0],
        "name": params[1],
        "is_demo": params[2],
        "graph": json.loads(graph_payload),
    }
    restored = project_from_row(row)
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
