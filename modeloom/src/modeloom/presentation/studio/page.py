"""Studio page — shadcn chrome + Composition A canvas (Plans 003/004/011/007/008)."""

from __future__ import annotations

import contextlib
from typing import Any

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.backend_health import BackendHealth
from modeloom.application.commands import CommandHost
from modeloom.application.studio_session import StudioSession, StudioSessionError
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.commands import CommandTarget
from modeloom.domain.templates import get_template, load_template_graph
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.inspector.panel import InspectorPanel
from modeloom.presentation.studio.canvas_viewport import CanvasViewport
from modeloom.presentation.studio.library import filter_catalog, group_catalog_by_category
from modeloom.presentation.studio.run_chrome import (
    build_run_log_panel,
    empty_run_state,
    paint_run_logs,
    wire_run_controls,
)
from modeloom.presentation.theme import Tokens

_DEFAULT_TEMPLATE_ID = "tmpl-sklearn-iris"


def build_studio_page(
    *,
    session: StudioSession | None = None,
    store: PersistencePort | None = None,
    health: BackendHealth | None = None,
    run_state: dict[str, Any] | None = None,
    page: ft.Page | None = None,
    command_host: CommandHost | None = None,
) -> ft.Control:
    """Build Studio. Pass ``session`` from ``open_template`` (Home gallery / Plan 006)."""
    if session is None:
        meta = get_template(_DEFAULT_TEMPLATE_ID)
        session = StudioSession(
            project_id=meta.project_id,
            graph=load_template_graph(_DEFAULT_TEMPLATE_ID),
        )
    studio = session
    state = run_state if run_state is not None else empty_run_state()
    host = command_host if command_host is not None else CommandHost()
    host.set_session(studio)
    host.extras["run_state"] = state
    registry = host.registry

    crumb = ft.Text("", size=13, color=Tokens.text_muted)
    dirty = ft.Text("", size=12, color=Tokens.warn)
    selected = ft.Text("", size=12, color=Tokens.text_muted)
    run_status = ft.Text(
        f"Run: {state.get('lifecycle', 'idle')}",
        size=12,
        color=Tokens.text_muted,
    )
    search = shad.Input(
        placeholder="Search nodes",
        width=200,
        on_change=lambda e: refresh_library(),
    )
    library_host = ft.Column(spacing=4, scroll=ft.ScrollMode.AUTO, expand=True)
    log_host = ft.ListView(expand=True, spacing=2, auto_scroll=True)

    def paint_chrome() -> None:
        crumb.value = " > ".join(studio.breadcrumb)
        dirty.value = "unsaved" if studio.dirty else "saved"
        dirty.color = Tokens.warn if studio.dirty else Tokens.ok
        sel = studio.selected_node_id or studio.selected_edge_id or "-"
        selected.value = f"Selected: {sel}"
        run_status.value = f"Run: {state.get('lifecycle', 'idle')}"
        if state.get("run_id"):
            run_status.value += f" · {state['run_id']}"
        with contextlib.suppress(RuntimeError):
            crumb.update()
            dirty.update()
            selected.update()
            run_status.update()

    def on_session_changed() -> None:
        paint_chrome()
        inspector.refresh()

    def refresh_studio_ui() -> None:
        viewport.rebuild()
        on_session_changed()

    host.set_ui_callback(refresh_studio_ui)

    def run_command(command_id: str, *, target: CommandTarget = CommandTarget.GLOBAL) -> None:
        try:
            host.execute(command_id, target=target, refresh_ui=True)
        except (StudioSessionError, RuntimeError, KeyError) as exc:
            viewport.set_status(str(exc))

    def prompt_rename_and_apply(node_id: str) -> None:
        current = studio.current_graph.nodes[node_id].title
        if page is None:
            studio.rename_node(node_id, f"{current} renamed")
            refresh_studio_ui()
            return
        field = shad.Input(placeholder="Node title", value=current, width=280)

        def _ok(_e: object) -> None:
            title = (field.value or "").strip()
            page.pop_dialog()
            if title:
                try:
                    host.execute(
                        "node.rename",
                        target=CommandTarget.NODE,
                        extra_overrides={"node_id": node_id, "new_title": title},
                    )
                except (StudioSessionError, RuntimeError, KeyError) as exc:
                    viewport.set_status(str(exc))

        def _cancel(_e: object) -> None:
            page.pop_dialog()

        page.show_dialog(
            shad.Dialog(
                title=ft.Text("Rename node"),
                content=field,
                actions=[
                    shad.Button(
                        content="Cancel",
                        variant=shad.ButtonVariant.GHOST,
                        size=shad.ButtonSize.SM,
                        on_click=_cancel,
                    ),
                    shad.Button(
                        content="Rename",
                        variant=shad.ButtonVariant.PRIMARY,
                        size=shad.ButtonSize.SM,
                        on_click=_ok,
                    ),
                ],
            )
        )

    host.extras["on_view_python"] = lambda: viewport.set_status(
        "View Python — open Inspector → View Python tab"
    )
    host.extras["on_run_from_here"] = lambda _nid: viewport.set_status(
        "Run from here — use Run pipeline (full-graph sim in v0.1)"
    )
    host.extras["prompt_rename"] = prompt_rename_and_apply

    viewport = CanvasViewport(
        studio,
        on_changed=on_session_changed,
        node_statuses=dict(state.get("node_statuses") or {}),
        command_registry=registry,
        command_extras=host.extras,
    )

    def inspector_command(command_id: str, node_id: str) -> None:
        try:
            host.execute(
                command_id,
                target=CommandTarget.NODE,
                extra_overrides={"node_id": node_id},
            )
        except (StudioSessionError, RuntimeError, KeyError) as exc:
            viewport.set_status(str(exc))

    inspector = InspectorPanel(
        studio,
        on_changed=paint_chrome,
        on_command=inspector_command,
    )
    run_btn, cancel_btn = wire_run_controls(
        studio=studio,
        store=store,
        health=health,
        state=state,
        viewport=viewport,
        log_host=log_host,
        paint_chrome=paint_chrome,
    )
    host.extras["on_run_pipeline"] = lambda: run_btn.on_click and run_btn.on_click(None)
    host.extras["on_cancel_run"] = lambda: cancel_btn.on_click and cancel_btn.on_click(None)

    # Keyboard shortcuts are bound once in the shell via CommandHost — not here.

    def refresh_library(_e: object | None = None) -> None:
        query = search.value or ""
        hits = filter_catalog(NODE_CATALOG, query)
        groups = group_catalog_by_category(hits)
        library_host.controls = [
            shad.Accordion(
                multiple=True,
                width=200,
                items=[
                    shad.AccordionItem(
                        value=category,
                        title=f"{category} ({len(nodes)})",
                        content=ft.Column(
                            spacing=2,
                            tight=True,
                            width=190,
                            controls=[
                                shad.Button(
                                    content=n.title,
                                    variant=shad.ButtonVariant.GHOST,
                                    size=shad.ButtonSize.SM,
                                    on_click=lambda _ev, tid=n.type_id: add_from_library(tid),
                                )
                                for n in nodes
                            ],
                        ),
                    )
                    for category, nodes in groups
                ],
            )
        ]
        with contextlib.suppress(RuntimeError):
            library_host.update()

    def add_from_library(type_id: str) -> None:
        studio.add_node_from_catalog(type_id)
        viewport.rebuild()
        on_session_changed()

    def on_back(_e: object) -> None:
        try:
            studio.collapse_to_parent()
            viewport.rebuild()
            on_session_changed()
            viewport.set_status("Back to parent")
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    def on_undo(_e: object) -> None:
        run_command("edit.undo")

    def on_redo(_e: object) -> None:
        run_command("edit.redo")

    def on_delete(_e: object) -> None:
        run_command("edit.delete")

    def on_save(_e: object) -> None:
        studio.mark_saved()
        paint_chrome()
        viewport.set_status("Marked saved (adapter save in Plan 006)")

    refresh_library()
    paint_chrome()
    paint_run_logs(log_host, state)

    lib_w = 220.0
    ins_sheet_w = 320.0

    library_panel = ft.Container(
        width=lib_w,
        bgcolor=Tokens.surface,
        padding=Tokens.space_sm,
        border=ft.Border.only(right=ft.BorderSide(1, Tokens.border)),
        content=ft.Column(
            expand=True,
            controls=[
                ft.Text("Node library", size=14, weight=ft.FontWeight.W_600),
                search,
                library_host,
            ],
        ),
    )
    canvas_panel = ft.Container(
        width=120,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        bgcolor=Tokens.surface,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.Container(expand=True, content=viewport.root),
                ft.Container(
                    height=28,
                    padding=ft.Padding.symmetric(horizontal=Tokens.space_sm),
                    bgcolor=Tokens.surface,
                    content=viewport.status_text,
                ),
                build_run_log_panel(log_host),
            ],
        ),
    )

    def _on_body_size(e: ft.LayoutSizeChangeEvent) -> None:
        w = float(e.width or 0)
        canvas_w = max(80.0, w - lib_w)
        if abs((canvas_panel.width or 0) - canvas_w) < 1:
            return
        canvas_panel.width = canvas_w
        with contextlib.suppress(RuntimeError):
            canvas_panel.update()

    inspector_body = ft.Container(
        width=ins_sheet_w,
        height=640,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[inspector.root],
        ),
    )
    inspector_open = False
    inspector_sheet = shad.Sheet(
        side=shad.SheetSide.RIGHT,
        title="Inspector",
        modal=True,
        content=inspector_body,
    )

    def _paint_inspector_btn() -> None:
        inspector_btn.leading = (
            shad.LucideIcons.PANEL_RIGHT_CLOSE
            if inspector_open
            else shad.LucideIcons.PANEL_RIGHT_OPEN
        )
        inspector_btn.content = "Close inspector" if inspector_open else "Inspector"
        with contextlib.suppress(RuntimeError):
            inspector_btn.update()

    def on_inspector_dismiss(_e: object) -> None:
        nonlocal inspector_open
        inspector_open = False
        _paint_inspector_btn()

    inspector_sheet.on_dismiss = on_inspector_dismiss

    def on_toggle_inspector(e: ft.ControlEvent) -> None:
        nonlocal inspector_open
        p = e.page
        if p is None:
            return
        if inspector_open:
            p.pop_dialog()
            inspector_open = False
        else:
            inspector_body.height = max(400.0, float(p.height or 700) - 96.0)
            p.show_dialog(inspector_sheet)
            inspector_open = True
        _paint_inspector_btn()

    inspector_btn = shad.Button(
        content="Inspector",
        leading=shad.LucideIcons.PANEL_RIGHT_OPEN,
        variant=shad.ButtonVariant.PRIMARY,
        size=shad.ButtonSize.SM,
        on_click=on_toggle_inspector,
    )

    toolbar = ft.Container(
        bgcolor=Tokens.surface,
        padding=ft.Padding.symmetric(horizontal=Tokens.space_sm, vertical=4),
        border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
        content=ft.Row(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                shad.Button(
                    content="Back",
                    variant=shad.ButtonVariant.GHOST,
                    size=shad.ButtonSize.SM,
                    on_click=on_back,
                ),
                crumb,
                dirty,
                selected,
                run_status,
                shad.Button(
                    content="Undo",
                    variant=shad.ButtonVariant.GHOST,
                    size=shad.ButtonSize.SM,
                    on_click=on_undo,
                ),
                shad.Button(
                    content="Redo",
                    variant=shad.ButtonVariant.GHOST,
                    size=shad.ButtonSize.SM,
                    on_click=on_redo,
                ),
                shad.Button(
                    content="Delete",
                    variant=shad.ButtonVariant.DESTRUCTIVE,
                    size=shad.ButtonSize.SM,
                    on_click=on_delete,
                ),
                shad.Button(
                    content="Save",
                    variant=shad.ButtonVariant.SECONDARY,
                    size=shad.ButtonSize.SM,
                    on_click=on_save,
                ),
                run_btn,
                cancel_btn,
                ft.Container(expand=True),
                inspector_btn,
            ],
        ),
    )

    body = ft.Container(
        expand=True,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        on_size_change=_on_body_size,
        content=ft.Row(
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[library_panel, canvas_panel],
        ),
    )

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[toolbar, body],
    )
