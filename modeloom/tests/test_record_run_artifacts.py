"""Plan 007 M4 — record_run_artifacts write path."""

from __future__ import annotations

import pytest

from modeloom.domain.runs import RunStatus
from modeloom.domain.templates.registry import load_template_graph
from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.memory import InMemoryPersistence
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.unavailable import UnavailablePersistence


def test_record_run_artifacts_writes_run_and_model() -> None:
    from modeloom.application.record_run_artifacts import record_run_artifacts
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    sim = simulate_run(store, project_id="proj-1", graph=graph, name="sim")
    model = record_run_artifacts(
        store,
        project_id="proj-1",
        run_id=sim.run_id,
        run_name=sim.run_id,
        status=sim.status,
        metrics=sim.metrics,
        framework="sklearn",
        model_name="SimModel",
        params_summary={"n_estimators": 100},
    )
    assert model.source_run_id == sim.run_id
    assert model.framework == "sklearn"
    runs = {r.id: r for r in store.list_runs("proj-1")}
    assert runs[sim.run_id].status is RunStatus.SUCCEEDED
    assert runs[sim.run_id].metrics == sim.metrics
    models = store.list_models("proj-1")
    assert any(m.id == model.id for m in models)


def test_record_run_artifacts_unavailable_raises() -> None:
    from modeloom.application.record_run_artifacts import record_run_artifacts

    store = UnavailablePersistence()
    with pytest.raises(PersistenceError):
        record_run_artifacts(
            store,
            project_id="proj-missing",
            run_id="run-x",
            run_name="x",
            status=RunStatus.SUCCEEDED,
            metrics={"accuracy": 0.9},
            framework="sklearn",
            model_name="M",
            params_summary={},
        )


def test_record_run_artifacts_unknown_project_raises() -> None:
    from modeloom.application.record_run_artifacts import record_run_artifacts

    store = InMemoryPersistence()
    with pytest.raises(PersistenceError, match="unknown project"):
        record_run_artifacts(
            store,
            project_id="proj-missing",
            run_id="run-x",
            run_name="x",
            status=RunStatus.SUCCEEDED,
            metrics={},
            framework="sklearn",
            model_name="M",
            params_summary={},
        )
