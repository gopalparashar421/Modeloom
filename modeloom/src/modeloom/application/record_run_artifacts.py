"""Persist run + model lineage after a simulated (or real) run (Plan 007 / H-002)."""

from __future__ import annotations

import uuid
from typing import Any

from modeloom.domain.runs import RunStatus
from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.models import ModelRecord, RunRecord
from modeloom.infrastructure.persistence.port import PersistencePort


def record_run_artifacts(
    store: PersistencePort,
    *,
    project_id: str,
    run_id: str,
    run_name: str,
    status: RunStatus,
    metrics: dict[str, float],
    framework: str,
    model_name: str,
    params_summary: dict[str, Any],
    model_id: str | None = None,
) -> ModelRecord:
    """Write/update run row and register a model with lineage. Raises PersistenceError."""
    if store.get_project(project_id) is None:
        raise PersistenceError(f"unknown project {project_id!r}")

    store.save_run(
        RunRecord(
            id=run_id,
            project_id=project_id,
            name=run_name,
            status=status,
            metrics=metrics,
            is_demo=False,
        )
    )

    mid = model_id or f"model-{uuid.uuid4().hex[:12]}"
    # Version: count existing models for this project with same name + 1
    existing = [m for m in store.list_models(project_id) if m.name == model_name]
    version = str(len(existing) + 1)
    model = ModelRecord(
        id=mid,
        project_id=project_id,
        name=model_name,
        version=version,
        source_run_id=run_id,
        framework=framework,
        status="registered" if status is RunStatus.SUCCEEDED else "failed",
        params_summary=params_summary,
        is_demo=False,
    )
    store.save_model(model)
    return model
