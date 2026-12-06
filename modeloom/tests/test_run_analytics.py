"""Plan 007 M3 — chart data binding from run/metric model."""

from __future__ import annotations

from modeloom.domain.runs import RunStatus
from modeloom.domain.templates.registry import load_template_graph
from modeloom.infrastructure.persistence.memory import InMemoryPersistence
from modeloom.infrastructure.persistence.models import ProjectRecord, RunRecord


def test_status_summary_includes_failed_and_cancelled() -> None:
    from modeloom.application.run_analytics import status_summary

    runs = [
        RunRecord(id="a", project_id="p", name="a", status=RunStatus.SUCCEEDED),
        RunRecord(id="b", project_id="p", name="b", status=RunStatus.FAILED),
        RunRecord(id="c", project_id="p", name="c", status=RunStatus.CANCELLED),
    ]
    summary = status_summary(runs)
    assert summary["succeeded"] == 1
    assert summary["failed"] == 1
    assert summary["cancelled"] == 1
    assert summary["queued"] == 0


def test_curve_from_simulated_series() -> None:
    from modeloom.application.run_analytics import selected_run_curve
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = load_template_graph("tmpl-sklearn-iris")
    store.save_project(ProjectRecord(id="p", name="t", graph=graph))
    sim = simulate_run(store, project_id="p", graph=graph, name="sim")
    curve = selected_run_curve(store, sim.run_id, metric_name="accuracy")
    assert len(curve) >= 1
    assert all(isinstance(x, float) and isinstance(y, float) for x, y in curve)
