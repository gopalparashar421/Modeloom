"""Health-gated run orchestration (Plan 007 FM-21/FM-22 + artifacts)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.application.params_summary import params_summary_from_graph
from modeloom.application.record_run_artifacts import record_run_artifacts
from modeloom.application.run_simulator import SimulateResult, simulate_run
from modeloom.domain.graph import GraphDocument
from modeloom.domain.runs import RunStatus
from modeloom.infrastructure.persistence.models import ModelRecord
from modeloom.infrastructure.persistence.port import PersistencePort


class StartRunError(RuntimeError):
    """Run refused (unhealthy backend) or orchestration failure."""


@dataclass
class StartRunResult:
    simulate: SimulateResult
    model: ModelRecord | None = None


def start_run(
    store: PersistencePort,
    health: BackendHealth,
    *,
    project_id: str,
    graph: GraphDocument,
    name: str,
    framework: str = "sklearn",
    model_name: str = "SimulatedModel",
    params_summary: dict[str, Any] | None = None,
    should_cancel: Callable[[], bool] | None = None,
    inject_stub_fault: bool = False,
) -> StartRunResult:
    """Refuse when Postgres/Redis unhealthy; otherwise simulate and record artifacts on success."""
    if not health.postgres_ok:
        raise StartRunError(f"Postgres unhealthy — {health.detail}")
    if not health.redis_ok:
        raise StartRunError(f"Redis unhealthy — {health.detail}")
    if health.status is not BackendStatus.READY:
        raise StartRunError(f"Backend not ready ({health.status.value}) — {health.detail}")

    sim = simulate_run(
        store,
        project_id=project_id,
        graph=graph,
        name=name,
        should_cancel=should_cancel,
        inject_stub_fault=inject_stub_fault,
    )

    model: ModelRecord | None = None
    if sim.status is RunStatus.SUCCEEDED:
        summary = params_summary if params_summary is not None else params_summary_from_graph(graph)
        model = record_run_artifacts(
            store,
            project_id=project_id,
            run_id=sim.run_id,
            run_name=name,
            status=sim.status,
            metrics=sim.metrics,
            framework=framework,
            model_name=model_name,
            params_summary=summary,
        )
    return StartRunResult(simulate=sim, model=model)
