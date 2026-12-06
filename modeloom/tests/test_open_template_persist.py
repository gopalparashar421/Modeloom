"""open_template must fail loudly if save does not round-trip."""

from __future__ import annotations

import pytest

from modeloom.application.open_template import OpenTemplateError, open_template
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)


class _SaveOnlyStore:
    """PersistencePort stub: save_project succeeds but get_project never sees it."""

    def save_project(self, project: ProjectRecord) -> None:
        return None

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
        return None

    def save_run(self, run: RunRecord) -> None:
        return None

    def save_model(self, model: ModelRecord) -> None:
        return None

    def get_app_state(self, key: str) -> dict:
        return {}

    def set_app_state(self, key: str, value: dict) -> None:
        return None


def test_open_template_raises_when_project_missing_after_save() -> None:
    with pytest.raises(OpenTemplateError, match="missing after save"):
        open_template(_SaveOnlyStore(), "tmpl-sklearn-iris")
