"""Chart data binding from shared run/metric model (Plan 007 / ADR-010)."""

from __future__ import annotations

from collections import Counter
from typing import Any

from modeloom.application.run_simulator import load_metric_series
from modeloom.domain.runs import RunStatus
from modeloom.infrastructure.persistence.models import RunRecord
from modeloom.infrastructure.persistence.port import PersistencePort


def status_summary(runs: list[RunRecord]) -> dict[str, int]:
    counts = Counter(r.status.value for r in runs)
    return {s.value: int(counts.get(s.value, 0)) for s in RunStatus}


def comparison_metric_bars(
    runs: list[RunRecord],
    *,
    metric_name: str = "accuracy",
) -> list[tuple[str, float]]:
    """(run label, value) for bar chart — includes failed/cancelled at 0 if missing."""
    out: list[tuple[str, float]] = []
    for run in runs:
        label = run.name or run.id
        val = float(run.metrics.get(metric_name, 0.0))
        out.append((label, val))
    return out


def selected_run_curve(
    store: PersistencePort,
    run_id: str,
    *,
    metric_name: str = "accuracy",
) -> list[tuple[float, float]]:
    """Indexed (x, y) points for line chart from persisted metric series."""
    points = load_metric_series(store, run_id)
    xs: list[tuple[float, float]] = []
    i = 0.0
    for p in points:
        if not isinstance(p, dict):
            continue
        if p.get("metric_name") != metric_name:
            continue
        try:
            y = float(p["metric_value"])
        except KeyError, TypeError, ValueError:
            continue
        xs.append((i, y))
        i += 1.0
    return xs


def recent_activity_points(runs: list[RunRecord], *, limit: int = 5) -> list[dict[str, Any]]:
    """Home mini-chart payload — newest-ish by id order, status-aware."""
    ordered = sorted(runs, key=lambda r: r.id, reverse=True)[:limit]
    return [
        {
            "id": r.id,
            "name": r.name,
            "status": r.status.value,
            "accuracy": float(r.metrics.get("accuracy", 0.0)),
        }
        for r in ordered
    ]
