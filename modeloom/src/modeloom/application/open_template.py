"""Open a starter template into a persisted project + StudioSession (Plan 005)."""

from __future__ import annotations

from modeloom.application.studio_session import StudioSession
from modeloom.domain.templates import get_template, load_template_graph
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.port import PersistencePort


class OpenTemplateError(RuntimeError):
    """Starter template could not be opened or persisted."""


def open_template(store: PersistencePort, template_id: str) -> StudioSession:
    """Create-or-open the project for ``template_id`` and return an editable session.

    First open persists a deep copy of the template graph under the template's
    stable ``project_id``. Later opens reuse the stored project so user edits
    survive (Home gallery → Studio).
    """
    meta = get_template(template_id)
    existing = store.get_project(meta.project_id)
    if existing is None:
        graph = load_template_graph(template_id)
        store.save_project(
            ProjectRecord(
                id=meta.project_id,
                name=meta.project_name,
                graph=graph,
                is_demo=False,
            )
        )
        project = store.get_project(meta.project_id)
        if project is None:
            raise OpenTemplateError(
                f"project {meta.project_id!r} missing after save for template {template_id!r}"
            )
    else:
        project = existing

    return StudioSession(
        project_id=project.id,
        graph=project.graph.model_copy(deep=True),
    )
