"""Studio Run/Cancel chrome + log helpers (Plan 007 review extract)."""

from __future__ import annotations

import contextlib
from collections.abc import Callable
from typing import Any

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.application.start_run import StartRunError, StartRunResult, start_run
from modeloom.application.studio_session import StudioSession
from modeloom.domain.runs import RunEventKind, RunStatus
from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.studio.canvas_viewport import CanvasViewport
from modeloom.presentation.theme import Tokens


def empty_run_state() -> dict[str, Any]:
    return {
        "log_lines": [],
        "node_statuses": {},
        "lifecycle": "idle",
        "run_id": None,
        "cancel": False,
        "running": False,
    }


def paint_run_logs(log_host: ft.ListView, state: dict[str, Any]) -> None:
    log_host.controls = [
        ft.Text(line, size=11, color=Tokens.text_muted, font_family="monospace")
        for line in state.get("log_lines", [])
    ] or [ft.Text("Run logs appear here (simulated).", size=11, color=Tokens.text_muted)]
    with contextlib.suppress(RuntimeError):
        log_host.update()


def apply_sim_result(
    result: Any,
    *,
    state: dict[str, Any],
    viewport: CanvasViewport,
    log_host: ft.ListView,
    paint_chrome: Callable[[], None],
) -> None:
    lines: list[str] = []
    for ev in result.events:
        if ev.kind is RunEventKind.LOG and ev.message:
            lines.append(ev.message)
        elif ev.kind is RunEventKind.STATE and ev.status is not None:
            lines.append(f"[{ev.status.value}] {ev.message or ''}".strip())
    state["log_lines"] = lines
    state["node_statuses"] = dict(result.node_statuses)
    state["lifecycle"] = result.status.value
    state["run_id"] = result.run_id
    state["running"] = False
    state["cancel"] = False
    viewport.set_node_statuses(state["node_statuses"])
    paint_run_logs(log_host, state)
    paint_chrome()
    viewport.set_status(f"Run {result.status.value}: {result.run_id}")


def build_run_log_panel(log_host: ft.ListView) -> ft.Control:
    return ft.Container(
        height=120,
        padding=Tokens.space_sm,
        bgcolor=Tokens.surface_elevated,
        border=ft.Border.only(top=ft.BorderSide(1, Tokens.border)),
        content=ft.Column(
            expand=True,
            spacing=4,
            controls=[
                ft.Text("Run log (simulated)", size=11, color=Tokens.warn),
                log_host,
            ],
        ),
    )


def wire_run_controls(
    *,
    studio: StudioSession,
    store: PersistencePort | None,
    health: BackendHealth | None,
    state: dict[str, Any],
    viewport: CanvasViewport,
    log_host: ft.ListView,
    paint_chrome: Callable[[], None],
) -> tuple[ft.Control, ft.Control]:
    """Return (run_btn, cancel_btn) with handlers; UI updates via page.run_task."""

    def on_run(e: object) -> None:
        if store is None or health is None:
            viewport.set_status("Run unavailable — store/health not wired")
            return
        if state.get("running"):
            viewport.set_status("Run already in progress")
            return
        if health.status is not BackendStatus.READY:
            viewport.set_status(f"Backend unhealthy — {health.detail}")
            state["lifecycle"] = "blocked"
            paint_chrome()
            return
        state["cancel"] = False
        state["running"] = True
        state["lifecycle"] = RunStatus.RUNNING.value
        paint_chrome()
        page = getattr(e, "page", None)

        def work() -> None:
            err: BaseException | None = None
            outcome: StartRunResult | None = None
            try:
                outcome = start_run(
                    store,
                    health,
                    project_id=studio.project_id,
                    graph=studio.graph,
                    name=f"sim-{studio.project_id[-8:]}",
                    should_cancel=lambda: bool(state.get("cancel")),
                )
            except (StartRunError, PersistenceError) as exc:
                err = exc

            def apply_ui_sync() -> None:
                if outcome is not None:
                    apply_sim_result(
                        outcome.simulate,
                        state=state,
                        viewport=viewport,
                        log_host=log_host,
                        paint_chrome=paint_chrome,
                    )
                    if outcome.model is not None:
                        state["log_lines"] = [
                            *list(state["log_lines"]),
                            f"Registered model {outcome.model.id} ← run {outcome.model.source_run_id}",
                        ]
                        paint_run_logs(log_host, state)
                    return
                assert err is not None
                state["running"] = False
                state["lifecycle"] = "failed"
                msg = f"Persist failed: {err}" if isinstance(err, PersistenceError) else str(err)
                state["log_lines"] = [*list(state.get("log_lines") or []), msg]
                paint_run_logs(log_host, state)
                paint_chrome()
                viewport.set_status(msg)

            async def apply_ui() -> None:
                apply_ui_sync()

            if page is not None:
                # Marshal control updates onto the page event loop (any thread).
                page.run_task(apply_ui)
            else:
                apply_ui_sync()

        if page is not None:
            page.run_thread(work)
        else:
            work()

    def on_cancel(_e: object) -> None:
        if not state.get("running"):
            viewport.set_status("Nothing to cancel")
            return
        state["cancel"] = True
        viewport.set_status("Cancel requested…")

    run_btn = shad.Button(
        content="Run",
        variant=shad.ButtonVariant.PRIMARY,
        size=shad.ButtonSize.SM,
        on_click=on_run,
    )
    cancel_btn = shad.Button(
        content="Cancel",
        variant=shad.ButtonVariant.SECONDARY,
        size=shad.ButtonSize.SM,
        on_click=on_cancel,
    )
    return run_btn, cancel_btn
