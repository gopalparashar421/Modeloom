"""Port stub when Postgres cannot be opened — UI still boots (ADR-007 unhealthy)."""

from __future__ import annotations

from typing import Any

from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)

_MSG = "Postgres unavailable — run `docker compose up -d` from the repo root"


class UnavailablePersistence:
    """Empty reads; all writes raise ``PersistenceError`` with recovery guidance."""

    def save_project(self, project: ProjectRecord) -> None:
        raise PersistenceError(_MSG)

    def get_project(self, project_id: str) -> ProjectRecord | None:
        return None

    def list_projects(self) -> list[ProjectRecord]:
        return []

    def list_datasets(self, project_id: str | None = None) -> list[DatasetRecord]:
        return []

    def list_runs(self, project_id: str | None = None) -> list[RunRecord]:
        return []

    def list_models(self, project_id: str | None = None) -> list[ModelRecord]:
        return []

    def save_dataset(self, dataset: DatasetRecord) -> None:
        raise PersistenceError(_MSG)

    def save_run(self, run: RunRecord) -> None:
        raise PersistenceError(_MSG)

    def save_model(self, model: ModelRecord) -> None:
        raise PersistenceError(_MSG)

    def get_app_state(self, key: str) -> dict[str, Any]:
        return {}

    def set_app_state(self, key: str, value: dict[str, Any]) -> None:
        raise PersistenceError(_MSG)
