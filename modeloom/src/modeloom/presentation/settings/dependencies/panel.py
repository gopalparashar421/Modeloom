"""Dependencies pack list + simulated install controls (Plan 009)."""

from __future__ import annotations

import contextlib
from typing import Any

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.pack_install import PackRow, list_pack_rows
from modeloom.infrastructure.installer.simulated import (
    InstallAction,
    InstallScenario,
    run_simulated_install,
)
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.theme import Tokens

_STAGE_ORDER = ("resolving", "downloading", "installing", "removing", "verifying", "done")
_UI_STAGE_DELAY_S = 0.25


def build_dependencies_panel(
    store: PersistencePort,
    *,
    page: ft.Page | None = None,
) -> ft.Control:
    """Curated pack list with simulated install/upgrade/remove (v0.1)."""
    state: dict[str, Any] = {
        "busy": False,
        "cancel": False,
        "active_pack": None,
        "log_lines": [],
    }

    list_host = ft.Column(spacing=Tokens.space_sm, tight=True)
    log_view = ft.ListView(height=140, spacing=2, auto_scroll=True)
    progress = ft.ProgressBar(value=0, bar_height=4, color=Tokens.accent)
    stage_text = ft.Text("Idle", size=12, color=Tokens.text_muted)
    fail_demo = shad.Switch(label="Demo failure (deterministic)", value=False)
    cancel_btn = shad.Button(
        content="Cancel",
        variant=shad.ButtonVariant.SECONDARY,
        size=shad.ButtonSize.SM,
        disabled=True,
    )

    def _paint_logs() -> None:
        log_view.controls = [
            ft.Text(line, size=11, color=Tokens.text_muted, font_family="Consolas")
            for line in state["log_lines"][-80:]
        ]
        with contextlib.suppress(RuntimeError):
            log_view.update()

    def _set_stage(stage: str) -> None:
        stage_text.value = f"Stage: {stage}"
        if stage in _STAGE_ORDER:
            progress.value = (_STAGE_ORDER.index(stage) + 1) / len(_STAGE_ORDER)
        elif stage in {"failed", "cancelled"}:
            progress.value = 0
        with contextlib.suppress(RuntimeError):
            stage_text.update()
            progress.update()

    def _append_log(line: str) -> None:
        state["log_lines"] = [*list(state["log_lines"]), line]
        _paint_logs()

    def _refresh_rows() -> None:
        rows = list_pack_rows(store)
        list_host.controls = [_row_control(row) for row in rows]
        with contextlib.suppress(RuntimeError):
            list_host.update()

    def _busy(on: bool) -> None:
        state["busy"] = on
        cancel_btn.disabled = not on
        with contextlib.suppress(RuntimeError):
            cancel_btn.update()
        _refresh_rows()

    def _run_action(pack_id: str, action: InstallAction) -> None:
        if state["busy"]:
            return
        state["cancel"] = False
        state["active_pack"] = pack_id
        state["log_lines"] = []
        _paint_logs()
        _set_stage("starting")
        _busy(True)

        scenario: InstallScenario = (
            "fail" if bool(getattr(fail_demo, "value", False)) and action != "remove" else "success"
        )

        def work() -> None:
            def on_event(stage: str, line: str) -> None:
                def apply() -> None:
                    _set_stage(stage)
                    _append_log(line)

                async def apply_async() -> None:
                    apply()

                if page is not None:
                    page.run_task(apply_async)
                else:
                    apply()

            result = run_simulated_install(
                store,
                pack_id=pack_id,
                action=action,
                on_event=on_event,
                should_cancel=lambda: bool(state.get("cancel")),
                scenario=scenario,
                stage_delay_s=_UI_STAGE_DELAY_S,
            )

            def finish() -> None:
                if result.cancelled:
                    _append_log("[simulated] cancelled — retry when ready")
                    _set_stage("cancelled")
                elif not result.ok:
                    _append_log("[simulated] failed — use Install again to retry")
                    _set_stage("failed")
                else:
                    _append_log(
                        "[simulated] done — v0.2 real installs will prompt "
                        "'restart workers to apply'"
                    )
                    _set_stage("done")
                state["active_pack"] = None
                _busy(False)

            async def finish_async() -> None:
                finish()

            if page is not None:
                page.run_task(finish_async)
            else:
                finish()

        if page is not None:
            page.run_thread(work)
        else:
            work()

    def _row_control(row: PackRow) -> ft.Control:
        busy = state["busy"]
        size_bit = (
            f"~{row.approx_size_mb:g} MB ({row.size_source}, {row.size_as_of})"
            if row.approx_size_mb is not None
            else "bundled"
        )
        status_color = Tokens.ok if row.status != "missing" else Tokens.warn
        status_label = row.status
        if row.simulated:
            status_label = f"{row.status} (simulated)"

        meta = ft.Column(
            spacing=2,
            tight=True,
            expand=True,
            controls=[
                ft.Text(row.title, weight=ft.FontWeight.W_600),
                ft.Text(row.description, size=12, color=Tokens.text_muted),
                ft.Text(
                    f"{status_label} · {size_bit}" + (f" · {row.version}" if row.version else ""),
                    size=11,
                    color=status_color,
                ),
            ],
        )
        if row.kind == "core":
            meta.controls.append(
                ft.Text(
                    "Packages: " + ", ".join(row.package_names),
                    size=10,
                    color=Tokens.text_muted,
                )
            )
            actions: list[ft.Control] = [
                ft.Text("Always installed", size=11, color=Tokens.ok),
            ]
        else:
            installed = row.status != "missing"
            actions = []
            if not installed:
                actions.append(
                    shad.Button(
                        content="Install",
                        variant=shad.ButtonVariant.PRIMARY,
                        size=shad.ButtonSize.SM,
                        disabled=busy,
                        on_click=lambda _e, pid=row.pack_id: _run_action(pid, "install"),
                    )
                )
            else:
                actions.append(
                    shad.Button(
                        content="Upgrade",
                        variant=shad.ButtonVariant.SECONDARY,
                        size=shad.ButtonSize.SM,
                        disabled=busy,
                        on_click=lambda _e, pid=row.pack_id: _run_action(pid, "upgrade"),
                    )
                )
                actions.append(
                    shad.Button(
                        content="Remove",
                        variant=shad.ButtonVariant.DESTRUCTIVE,
                        size=shad.ButtonSize.SM,
                        disabled=busy,
                        on_click=lambda _e, pid=row.pack_id: _run_action(pid, "remove"),
                    )
                )

        return ft.Container(
            padding=ft.Padding.symmetric(vertical=6),
            border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
            content=ft.Row(
                spacing=Tokens.space_sm,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    meta,
                    ft.Row(spacing=6, tight=True, controls=actions),
                ],
            ),
        )

    def on_cancel(_e: object) -> None:
        if state["busy"]:
            state["cancel"] = True
            _append_log("[simulated] cancel requested…")

    cancel_btn.on_click = on_cancel
    _refresh_rows()

    return ft.Column(
        spacing=Tokens.space_md,
        tight=True,
        controls=[
            ft.Text(
                "Curated packs only — there is no free-text package install. "
                "v0.1 actions are simulated and labeled; real uv installs arrive in v0.2 "
                "and will end with “restart workers to apply.”",
                size=12,
                color=Tokens.warn,
            ),
            list_host,
            ft.Text("Install log (simulated)", size=13, weight=ft.FontWeight.W_600),
            stage_text,
            progress,
            fail_demo,
            cancel_btn,
            ft.Container(
                bgcolor=Tokens.surface,
                border=ft.Border.all(1, Tokens.border),
                border_radius=6,
                padding=Tokens.space_sm,
                content=log_view,
            ),
        ],
    )
