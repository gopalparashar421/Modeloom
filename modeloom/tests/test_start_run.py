"""Plan 007 — health-gated start_run (FM-21/FM-22)."""

from __future__ import annotations

import pytest

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.domain.runs import RunStatus
from modeloom.domain.templates.registry import load_template_graph
from modeloom.infrastructure.persistence.memory import InMemoryPersistence
from modeloom.infrastructure.persistence.models import ProjectRecord


def test_start_run_refuses_unhealthy_postgres() -> None:
    from modeloom.application.start_run import StartRunError, start_run

    store = InMemoryPersistence()
    graph = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    health = BackendHealth(status=BackendStatus.UNHEALTHY, postgres_ok=False, redis_ok=True)
    with pytest.raises(StartRunError, match="Postgres"):
        start_run(store, health, project_id="proj-1", graph=graph, name="x")


def test_start_run_refuses_unhealthy_redis() -> None:
    from modeloom.application.start_run import StartRunError, start_run

    store = InMemoryPersistence()
    graph = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    health = BackendHealth(status=BackendStatus.UNHEALTHY, postgres_ok=True, redis_ok=False)
    with pytest.raises(StartRunError, match="Redis"):
        start_run(store, health, project_id="proj-1", graph=graph, name="x")


def test_start_run_success_records_artifacts() -> None:
    from modeloom.application.start_run import start_run

    store = InMemoryPersistence()
    graph = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    health = BackendHealth(status=BackendStatus.READY, postgres_ok=True, redis_ok=True)
    result = start_run(
        store,
        health,
        project_id="proj-1",
        graph=graph,
        name="ok",
        framework="sklearn",
    )
    assert result.simulate.status is RunStatus.SUCCEEDED
    assert result.model is not None
    assert any(m.id == result.model.id for m in store.list_models("proj-1"))
    # Trainer params (not load dataset_name alone)
    assert (
        "estimator" in result.model.params_summary or "n_estimators" in result.model.params_summary
    )
