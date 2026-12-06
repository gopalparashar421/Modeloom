"""Create an empty persisted project and return a StudioSession (Plan 006 M1)."""

from __future__ import annotations

import uuid

from modeloom.application.studio_session import StudioSession
from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.port import PersistencePort


class CreateProjectError(RuntimeError):
    """Empty project could not be persisted or reloaded."""


def create_empty_project(
    store: PersistencePort,
    *,
    name: str | None = None,
) -> StudioSession:
    """Persist a blank graph project and open it as a Studio session."""
    project_id = f"proj-{uuid.uuid4().hex[:12]}"
    project_name = name.strip() if name and name.strip() else "Untitled Project"
    graph = GraphDocument(id=f"{project_id}:main", name=project_name)
    store.save_project(
        ProjectRecord(
            id=project_id,
            name=project_name,
            graph=graph,
            is_demo=False,
        )
    )
    project = store.get_project(project_id)
    if project is None:
        raise CreateProjectError(f"project {project_id!r} missing after save")
    return StudioSession(
        project_id=project.id,
        graph=project.graph.model_copy(deep=True),
    )
