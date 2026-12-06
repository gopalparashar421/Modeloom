"""Open an existing persisted project into a StudioSession (Plan 006 M1)."""

from __future__ import annotations

from modeloom.application.studio_session import StudioSession
from modeloom.infrastructure.persistence.port import PersistencePort


class OpenProjectError(RuntimeError):
    """Project could not be opened from persistence."""


def open_project(store: PersistencePort, project_id: str) -> StudioSession:
    project = store.get_project(project_id)
    if project is None:
        raise OpenProjectError(f"unknown project {project_id!r}")
    return StudioSession(
        project_id=project.id,
        graph=project.graph.model_copy(deep=True),
    )
