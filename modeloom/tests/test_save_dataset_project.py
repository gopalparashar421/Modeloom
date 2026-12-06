"""save_dataset rejects unknown project_id (review: FK guard in adapter)."""

from __future__ import annotations

import pytest

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence import (
    DatasetRecord,
    InMemoryPersistence,
    PersistenceError,
    ProjectRecord,
)


def test_save_dataset_requires_existing_project() -> None:
    store = InMemoryPersistence()
    with pytest.raises(PersistenceError, match="unknown project"):
        store.save_dataset(
            DatasetRecord(
                id="ds-orphan",
                name="Orphan",
                project_id="proj-missing",
                source="/tmp/x.csv",
            )
        )


def test_save_dataset_ok_when_project_exists() -> None:
    store = InMemoryPersistence()
    store.save_project(
        ProjectRecord(
            id="proj-ok",
            name="OK",
            graph=GraphDocument(id="g", name="G"),
        )
    )
    store.save_dataset(
        DatasetRecord(
            id="ds-1",
            name="CSV",
            project_id="proj-ok",
            source="/data.csv",
        )
    )
    assert store.list_datasets("proj-ok")[0].id == "ds-1"
