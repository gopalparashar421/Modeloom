"""Registry lineage from stored fields only (Plan 006 M3 / H-002)."""

from __future__ import annotations

from modeloom.application.model_lineage import model_lineage_fields
from modeloom.infrastructure.persistence import DatasetRecord, InMemoryPersistence
from modeloom.infrastructure.persistence.seed import (
    DEMO_MODEL_ID,
    DEMO_PROJECT_ID,
    DEMO_RUN_ID,
    seed_demo_universe,
)


def test_lineage_from_stored_model_and_run() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    model = next(m for m in store.list_models() if m.id == DEMO_MODEL_ID)
    lineage = model_lineage_fields(store, model)
    assert lineage["model_id"] == DEMO_MODEL_ID
    assert lineage["source_run_id"] == DEMO_RUN_ID
    assert lineage["framework"] == "sklearn"
    assert lineage["params_summary"] == {"n_estimators": 100}
    # Exactly one project dataset in seed → sole id is OK
    assert lineage["dataset_id"] == "ds-demo-iris"


def test_lineage_dataset_none_when_ambiguous() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    store.save_dataset(
        DatasetRecord(
            id="ds-extra",
            name="Extra",
            project_id=DEMO_PROJECT_ID,
            source="other",
        )
    )
    model = next(m for m in store.list_models() if m.id == DEMO_MODEL_ID)
    lineage = model_lineage_fields(store, model)
    assert lineage["dataset_id"] is None
