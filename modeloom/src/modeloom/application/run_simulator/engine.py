"""Deterministic stub run engine (ADR-002 event stream)."""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from modeloom.application.run_simulator.errors import StubServiceError
from modeloom.application.run_simulator.validate import validate_graph_for_run
from modeloom.domain.graph import GraphDocument, GraphValidationError
from modeloom.domain.runs import RunEvent, RunEventKind, RunStatus
from modeloom.infrastructure.persistence.models import RunRecord
from modeloom.infrastructure.persistence.port import PersistencePort

METRIC_SERIES_KEY_PREFIX = "runs.metric_series."


@dataclass
class SimulateResult:
    run_id: str
    status: RunStatus
    events: list[RunEvent] = field(default_factory=list)
    metrics: dict[str, float] = field(default_factory=dict)
    message: str | None = None
    error_type: type[BaseException] | None = None
    node_statuses: dict[str, str] = field(default_factory=dict)


def _state(run_id: str, status: RunStatus, message: str | None = None, **extra: Any) -> RunEvent:
    return RunEvent(
        run_id=run_id,
        kind=RunEventKind.STATE,
        status=status,
        message=message,
        extra=extra,
    )


def _log(run_id: str, message: str, *, node_id: str | None = None) -> RunEvent:
    return RunEvent(
        run_id=run_id,
        kind=RunEventKind.LOG,
        message=message,
        node_id=node_id,
    )


def _progress(run_id: str, progress: float, *, node_id: str | None = None) -> RunEvent:
    return RunEvent(
        run_id=run_id,
        kind=RunEventKind.PROGRESS,
        progress=progress,
        node_id=node_id,
    )


def _metric(run_id: str, name: str, value: float, *, node_id: str | None = None) -> RunEvent:
    return RunEvent(
        run_id=run_id,
        kind=RunEventKind.METRIC,
        metric_name=name,
        metric_value=value,
        node_id=node_id,
    )


def _persist_run(
    store: PersistencePort,
    *,
    run_id: str,
    project_id: str,
    name: str,
    status: RunStatus,
    metrics: dict[str, float],
) -> None:
    store.save_run(
        RunRecord(
            id=run_id,
            project_id=project_id,
            name=name,
            status=status,
            metrics=metrics,
            is_demo=False,
        )
    )


def _save_metric_series(store: PersistencePort, run_id: str, events: list[RunEvent]) -> None:
    series = [
        {
            "metric_name": e.metric_name,
            "metric_value": e.metric_value,
            "node_id": e.node_id,
        }
        for e in events
        if e.kind is RunEventKind.METRIC
        and e.metric_name is not None
        and e.metric_value is not None
    ]
    store.set_app_state(f"{METRIC_SERIES_KEY_PREFIX}{run_id}", {"points": series})


def load_metric_series(store: PersistencePort, run_id: str) -> list[dict[str, Any]]:
    data = store.get_app_state(f"{METRIC_SERIES_KEY_PREFIX}{run_id}")
    points = data.get("points")
    return list(points) if isinstance(points, list) else []


def simulate_run(
    store: PersistencePort,
    *,
    project_id: str,
    graph: GraphDocument,
    name: str,
    should_cancel: Callable[[], bool] | None = None,
    inject_stub_fault: bool = False,
    run_id: str | None = None,
) -> SimulateResult:
    """Validate, script a run, persist terminal RunRecord + metric series.

    v0.1 scope: scripts **root-level** ``graph.nodes`` only (compound cards as
    steps). Nested subgraph atoms are not individually simulated — intentional
    stub depth, not a silent omission.
    """
    rid = run_id or f"run-{uuid.uuid4().hex[:12]}"
    events: list[RunEvent] = []
    node_statuses: dict[str, str] = dict.fromkeys(graph.nodes, "pending")

    try:
        validate_graph_for_run(graph)
    except GraphValidationError as exc:
        msg = str(exc)
        events.append(_state(rid, RunStatus.FAILED, msg))
        events.append(_log(rid, f"Validation failed: {msg}"))
        _persist_run(
            store,
            run_id=rid,
            project_id=project_id,
            name=name,
            status=RunStatus.FAILED,
            metrics={},
        )
        return SimulateResult(
            run_id=rid,
            status=RunStatus.FAILED,
            events=events,
            message=msg,
            error_type=GraphValidationError,
            node_statuses=node_statuses,
        )

    events.append(_state(rid, RunStatus.QUEUED, "Run queued (simulated)"))
    events.append(_log(rid, "Simulator accepted graph — scripted run starting"))
    events.append(_state(rid, RunStatus.RUNNING, "Run started"))
    _persist_run(
        store,
        run_id=rid,
        project_id=project_id,
        name=name,
        status=RunStatus.RUNNING,
        metrics={},
    )

    node_ids = list(graph.nodes.keys())
    metrics: dict[str, float] = {}

    try:
        for i, node_id in enumerate(node_ids):
            if should_cancel is not None:
                # Brief yield so Studio Cancel can flip the flag between nodes.
                time.sleep(0.02)
            if should_cancel is not None and should_cancel():
                events.append(_log(rid, "Cancel requested", node_id=node_id))
                events.append(_state(rid, RunStatus.CANCELLED, "Cancelled by user"))
                for nid in node_ids[i:]:
                    node_statuses[nid] = "cancelled"
                _persist_run(
                    store,
                    run_id=rid,
                    project_id=project_id,
                    name=name,
                    status=RunStatus.CANCELLED,
                    metrics=metrics,
                )
                _save_metric_series(store, rid, events)
                return SimulateResult(
                    run_id=rid,
                    status=RunStatus.CANCELLED,
                    events=events,
                    metrics=metrics,
                    message="Cancelled by user",
                    node_statuses=node_statuses,
                )

            if inject_stub_fault and i == max(1, len(node_ids) // 2):
                raise StubServiceError("simulated executor fault (FM-23)")

            node_statuses[node_id] = "running"
            title = graph.nodes[node_id].title
            events.append(_log(rid, f"Executing node {title}", node_id=node_id))
            progress = (i + 1) / max(len(node_ids), 1)
            events.append(_progress(rid, progress, node_id=node_id))
            # Curated stub metrics — labeled simulated via log line once.
            acc = 0.7 + 0.25 * progress
            loss = max(0.05, 0.4 * (1.0 - progress))
            events.append(_metric(rid, "accuracy", round(acc, 4), node_id=node_id))
            events.append(_metric(rid, "loss", round(loss, 4), node_id=node_id))
            metrics["accuracy"] = round(acc, 4)
            metrics["loss"] = round(loss, 4)
            node_statuses[node_id] = "succeeded"

        events.append(_log(rid, "Simulated run complete (not real training)"))
        events.append(_state(rid, RunStatus.SUCCEEDED, "Succeeded"))
        _persist_run(
            store,
            run_id=rid,
            project_id=project_id,
            name=name,
            status=RunStatus.SUCCEEDED,
            metrics=metrics,
        )
        _save_metric_series(store, rid, events)
        return SimulateResult(
            run_id=rid,
            status=RunStatus.SUCCEEDED,
            events=events,
            metrics=metrics,
            node_statuses=node_statuses,
        )
    except StubServiceError as exc:
        msg = str(exc)
        events.append(_log(rid, f"Stub fault: {msg}"))
        events.append(_state(rid, RunStatus.FAILED, msg))
        _persist_run(
            store,
            run_id=rid,
            project_id=project_id,
            name=name,
            status=RunStatus.FAILED,
            metrics=metrics,
        )
        _save_metric_series(store, rid, events)
        return SimulateResult(
            run_id=rid,
            status=RunStatus.FAILED,
            events=events,
            metrics=metrics,
            message=msg,
            error_type=StubServiceError,
            node_statuses=node_statuses,
        )
