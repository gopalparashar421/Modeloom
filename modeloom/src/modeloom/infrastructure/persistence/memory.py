"""In-memory adapter — automated tests only (not a product no-Docker mode)."""

from __future__ import annotations

from typing import Any

from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)


class InMemoryPersistence:
    def __init__(self) -> None:
        self._projects: dict[str, ProjectRecord] = {}
        self._datasets: dict[str, DatasetRecord] = {}
        self._runs: dict[str, RunRecord] = {}
        self._models: dict[str, ModelRecord] = {}
        self._app_state: dict[str, dict[str, Any]] = {}

    def save_project(self, project: ProjectRecord) -> None:
        self._projects[project.id] = project.model_copy(deep=True)

    def get_project(self, project_id: str) -> ProjectRecord | None:
        project = self._projects.get(project_id)
        return project.model_copy(deep=True) if project else None

    def list_projects(self) -> list[ProjectRecord]:
        return [p.model_copy(deep=True) for p in self._projects.values()]

    def list_datasets(self, project_id: str | None = None) -> list[DatasetRecord]:
        rows = self._datasets.values()
        if project_id is not None:
            rows = [d for d in rows if d.project_id == project_id]
        return [d.model_copy(deep=True) for d in rows]

    def list_runs(self, project_id: str | None = None) -> list[RunRecord]:
        rows = self._runs.values()
        if project_id is not None:
            rows = [r for r in rows if r.project_id == project_id]
        return [r.model_copy(deep=True) for r in rows]

    def list_models(self, project_id: str | None = None) -> list[ModelRecord]:
        rows = self._models.values()
        if project_id is not None:
            rows = [m for m in rows if m.project_id == project_id]
        return [m.model_copy(deep=True) for m in rows]

    def save_dataset(self, dataset: DatasetRecord) -> None:
        if dataset.project_id not in self._projects:
            raise PersistenceError(f"unknown project {dataset.project_id!r}")
        self._datasets[dataset.id] = dataset.model_copy(deep=True)

    def save_run(self, run: RunRecord) -> None:
        self._runs[run.id] = run.model_copy(deep=True)

    def save_model(self, model: ModelRecord) -> None:
        self._models[model.id] = model.model_copy(deep=True)

    def get_app_state(self, key: str) -> dict[str, Any]:
        value = self._app_state.get(key)
        return dict(value) if value is not None else {}

    def set_app_state(self, key: str, value: dict[str, Any]) -> None:
        self._app_state[key] = dict(value)
