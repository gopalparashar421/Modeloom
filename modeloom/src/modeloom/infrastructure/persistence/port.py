"""Persistence port — views never open drivers directly."""

from __future__ import annotations

from typing import Protocol

from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)


class PersistencePort(Protocol):
    def save_project(self, project: ProjectRecord) -> None: ...

    def get_project(self, project_id: str) -> ProjectRecord | None: ...

    def list_projects(self) -> list[ProjectRecord]: ...

    def list_datasets(self, project_id: str | None = None) -> list[DatasetRecord]: ...

    def list_runs(self, project_id: str | None = None) -> list[RunRecord]: ...

    def list_models(self, project_id: str | None = None) -> list[ModelRecord]: ...

    def save_dataset(self, dataset: DatasetRecord) -> None: ...

    def save_run(self, run: RunRecord) -> None: ...

    def save_model(self, model: ModelRecord) -> None: ...
