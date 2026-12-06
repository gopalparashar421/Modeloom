"""Registry lineage from stored adapter fields only (Plan 006 M3 / H-002)."""

from __future__ import annotations

from typing import Any

from modeloom.infrastructure.persistence.models import ModelRecord
from modeloom.infrastructure.persistence.port import PersistencePort


def model_lineage_fields(store: PersistencePort, model: ModelRecord) -> dict[str, Any]:
    """Build a lineage dict from persisted model fields.

    ``dataset_id`` is set only when exactly one dataset exists on the project's
    stored rows — never guessed among multiple (H-002).
    """
    datasets = store.list_datasets(model.project_id)
    dataset_id = datasets[0].id if len(datasets) == 1 else None

    return {
        "model_id": model.id,
        "name": model.name,
        "version": model.version,
        "source_run_id": model.source_run_id,
        "framework": model.framework,
        "status": model.status,
        "params_summary": dict(model.params_summary),
        "project_id": model.project_id,
        "dataset_id": dataset_id,
        "is_demo": model.is_demo,
    }
