"""Experiments analytics dashboard — flet-charts on shared run model (Plan 007)."""

from __future__ import annotations

import contextlib

import flet as ft
import flet_charts as charts

from modeloom.application.commands import CommandRegistry, build_default_registry
from modeloom.application.run_analytics import (
    comparison_metric_bars,
    selected_run_curve,
    status_summary,
)
from modeloom.infrastructure.persistence.models import RunRecord
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.pages._layout import list_card_with_row_menu, page_scaffold
from modeloom.presentation.theme import Tokens


def _line_chart(points: list[tuple[float, float]]) -> ft.Control:
    if not points:
        return ft.Text("No metric series for this run (simulated).", color=Tokens.text_muted)
    data = charts.LineChartData(
        points=[charts.LineChartDataPoint(x, y) for x, y in points],
        color=Tokens.accent,
        stroke_width=2,
        curved=True,
        point=True,
    )
    return charts.LineChart(
        data_series=[data],
        bgcolor=Tokens.surface,
        border=ft.Border.all(1, Tokens.border),
        min_y=0,
        max_y=1.05,
        height=220,
        expand=True,
        interactive=True,
    )


def _bar_chart(bars: list[tuple[str, float]]) -> ft.Control:
    if not bars:
        return ft.Text("No runs to compare.", color=Tokens.text_muted)
    groups = [
        charts.BarChartGroup(
            x=i,
            rods=[
                charts.BarChartRod(
                    from_y=0,
                    to_y=val,
                    width=14,
                    color=Tokens.accent,
                    tooltip=f"{label}: {val:.3f}",
                )
            ],
        )
        for i, (label, val) in enumerate(bars)
    ]
    return charts.BarChart(
        groups=groups,
        bgcolor=Tokens.surface,
        border=ft.Border.all(1, Tokens.border),
        min_y=0,
        max_y=max((v for _, v in bars), default=1.0) * 1.1 or 1.0,
        height=220,
        expand=True,
        interactive=True,
        bottom_axis=charts.ChartAxis(
            labels=[
                charts.ChartAxisLabel(value=float(i), label=ft.Text(label[:10], size=10))
                for i, (label, _) in enumerate(bars)
            ],
            label_size=32,
        ),
    )


def _status_pie(summary: dict[str, int]) -> ft.Control:
    colors = {
        "succeeded": Tokens.ok,
        "failed": Tokens.danger,
        "cancelled": Tokens.warn,
        "queued": Tokens.text_muted,
        "running": Tokens.accent,
    }
    sections = [
        charts.PieChartSection(
            value=float(count),
            title=f"{status}\n{count}",
            title_style=ft.TextStyle(size=11, color=Tokens.text),
            color=colors.get(status, Tokens.text_muted),
            radius=50,
        )
        for status, count in summary.items()
        if count > 0
    ]
    if not sections:
        return ft.Text("No run statuses yet.", color=Tokens.text_muted)
    return charts.PieChart(
        sections=sections,
        sections_space=2,
        center_space_radius=28,
        height=200,
        expand=True,
    )


def build_experiments_page(
    store: PersistencePort,
    *,
    project_id: str | None = None,
    registry: CommandRegistry | None = None,
) -> ft.Control:
    """List/chart runs. When ``project_id`` is set, scope to that project; else all projects."""
    reg = registry if registry is not None else build_default_registry()
    runs = store.list_runs(project_id)
    runs_sorted = sorted(runs, key=lambda r: r.id, reverse=True)
    scope_note = (
        f"Scoped to project {project_id}."
        if project_id
        else "All projects — open a Studio session to scope to one project."
    )
    selected: dict[str, RunRecord | None] = {"run": runs_sorted[0] if runs_sorted else None}

    list_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO, expand=True)
    curve_host = ft.Container(expand=True, content=ft.Text("Select a run", color=Tokens.text_muted))
    bars_host = ft.Container(expand=True)
    status_host = ft.Container(height=220)

    def paint_charts() -> None:
        run = selected["run"]
        if run is None:
            curve_host.content = ft.Text("Select a run", color=Tokens.text_muted)
        else:
            pts = selected_run_curve(store, run.id, metric_name="accuracy")
            curve_host.content = ft.Column(
                spacing=4,
                controls=[
                    ft.Text(
                        f"Accuracy curve — {run.name} ({run.status.value})",
                        size=13,
                        weight=ft.FontWeight.W_600,
                    ),
                    ft.Text("Simulated series", size=11, color=Tokens.warn),
                    _line_chart(pts),
                ],
            )
        bars = comparison_metric_bars(runs_sorted, metric_name="accuracy")
        bars_host.content = ft.Column(
            spacing=4,
            controls=[
                ft.Text("Accuracy comparison", size=13, weight=ft.FontWeight.W_600),
                _bar_chart(bars),
            ],
        )
        status_host.content = ft.Column(
            spacing=4,
            controls=[
                ft.Text("Run status summary", size=13, weight=ft.FontWeight.W_600),
                _status_pie(status_summary(runs_sorted)),
            ],
        )
        with contextlib.suppress(RuntimeError):
            curve_host.update()
            bars_host.update()
            status_host.update()

    def _select(run: RunRecord) -> None:
        selected["run"] = run
        paint_charts()

    if not runs_sorted:
        list_host.controls = [
            ft.Text(
                "No runs yet — press Run in Studio to simulate one.",
                color=Tokens.text_muted,
            )
        ]
    else:
        list_host.controls = [
            list_card_with_row_menu(
                title=r.name + ("  · demo" if r.is_demo else ""),
                subtitle=f"{r.status.value}  ·  {r.id}",
                trailing=(
                    f"acc {r.metrics['accuracy']:.2f}"
                    if "accuracy" in r.metrics
                    else r.status.value
                ),
                row_id=r.id,
                registry=reg,
                handlers={
                    "open": lambda rid, _e, run=r: _select(run),
                    "copy_id": lambda rid, _e: None,
                    "rename": lambda rid, _e: None,
                    "duplicate": lambda rid, _e: None,
                    "delete": lambda rid, _e: None,
                },
                on_click=lambda _e, run=r: _select(run),
            )
            for r in runs_sorted
        ]

    paint_charts()

    body = ft.Column(
        expand=True,
        spacing=Tokens.space_md,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Row(
                expand=False,
                spacing=Tokens.space_md,
                controls=[
                    ft.Container(width=320, content=list_host),
                    ft.Container(expand=True, content=curve_host),
                ],
            ),
            ft.Row(
                spacing=Tokens.space_md,
                controls=[
                    ft.Container(expand=2, content=bars_host),
                    ft.Container(expand=1, content=status_host),
                ],
            ),
        ],
    )
    return page_scaffold(
        "Experiments",
        subtitle=f"Simulated runs — charts use the shared run/metric model. {scope_note}",
        body=body,
    )
