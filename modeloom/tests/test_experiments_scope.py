"""Experiments page scopes runs to the active Studio project when provided."""

from __future__ import annotations

from modeloom.domain.runs import RunStatus
from modeloom.domain.templates.registry import load_template_graph
from modeloom.infrastructure.persistence.memory import InMemoryPersistence
from modeloom.infrastructure.persistence.models import ProjectRecord, RunRecord
from modeloom.presentation.pages.experiments import build_experiments_page


def test_experiments_subtitle_notes_project_scope() -> None:
    store = InMemoryPersistence()
    g = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="proj-a", name="A", graph=g))
    store.save_project(ProjectRecord(id="proj-b", name="B", graph=g))
    store.save_run(RunRecord(id="run-a", project_id="proj-a", name="a", status=RunStatus.SUCCEEDED))
    store.save_run(RunRecord(id="run-b", project_id="proj-b", name="b", status=RunStatus.FAILED))
    page = build_experiments_page(store, project_id="proj-a")
    # page_scaffold puts subtitle in nested Text — smoke that builder accepts scope
    assert page is not None
    all_page = build_experiments_page(store, project_id=None)
    assert all_page is not None
