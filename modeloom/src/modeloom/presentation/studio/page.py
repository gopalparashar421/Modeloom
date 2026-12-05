"""Studio page — library + CanvasViewport + inspector (Plans 003/004)."""

from __future__ import annotations

import contextlib

import flet as ft

from modeloom.application.studio_session import StudioSession, StudioSessionError
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.template_skeletons import SKLEARN_SKELETON
from modeloom.infrastructure.persistence.seed import DEMO_PROJECT_ID
from modeloom.presentation.inspector.panel import InspectorPanel
from modeloom.presentation.studio.canvas_viewport import CanvasViewport
from modeloom.presentation.studio.library import filter_catalog, group_catalog_by_category
from modeloom.presentation.theme import Tokens


def build_studio_page(*, session: StudioSession | None = None) -> ft.Control:
    studio = session or StudioSession(
        project_id=DEMO_PROJECT_ID,
        graph=SKLEARN_SKELETON.model_copy(deep=True),
    )

    crumb = ft.Text("", size=13, color=Tokens.text_muted)
    dirty = ft.Text("", size=12, color=Tokens.warn)
    selected = ft.Text("", size=12, color=Tokens.text_muted)
    search = ft.TextField(
        hint_text="Search nodes",
        dense=True,
        color=Tokens.text,
        border_color=Tokens.border,
    )
    library_list = ft.Column(spacing=4, scroll=ft.ScrollMode.AUTO, expand=True)

    def paint_chrome() -> None:
        crumb.value = " > ".join(studio.breadcrumb)
        dirty.value = "unsaved" if studio.dirty else "saved"
        dirty.color = Tokens.warn if studio.dirty else Tokens.ok
        sel = studio.selected_node_id or studio.selected_edge_id or "-"
        selected.value = f"Selected: {sel}"
        with contextlib.suppress(RuntimeError):
            crumb.update()
            dirty.update()
            selected.update()

    def on_session_changed() -> None:
        paint_chrome()
        inspector.refresh()

    def on_expand_from_inspector(node_id: str) -> None:
        try:
            studio.expand_node(node_id)
            viewport.rebuild()
            on_session_changed()
            viewport.set_status(f"Expanded {node_id}")
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    viewport = CanvasViewport(studio, on_changed=on_session_changed)
    inspector = InspectorPanel(
        studio,
        on_changed=paint_chrome,
        on_expand=on_expand_from_inspector,
    )

    def refresh_library(_e: ft.ControlEvent | None = None) -> None:
        hits = filter_catalog(NODE_CATALOG, search.value or "")
        groups = group_catalog_by_category(hits)
        library_list.controls = [
            ft.ExpansionTile(
                title=ft.Text(
                    f"{category} ({len(nodes)})",
                    color=Tokens.text,
                    size=13,
                    weight=ft.FontWeight.W_600,
                ),
                dense=True,
                expanded=True,
                maintain_state=True,
                collapsed_text_color=Tokens.text,
                text_color=Tokens.text,
                icon_color=Tokens.text_muted,
                collapsed_icon_color=Tokens.text_muted,
                bgcolor=Tokens.surface,
                collapsed_bgcolor=Tokens.surface,
                controls=[
                    ft.ListTile(
                        title=ft.Text(n.title, color=Tokens.text, size=13),
                        dense=True,
                        on_click=lambda _ev, tid=n.type_id: add_from_library(tid),
                    )
                    for n in nodes
                ],
            )
            for category, nodes in groups
        ]
        with contextlib.suppress(RuntimeError):
            library_list.update()

    def add_from_library(type_id: str) -> None:
        studio.add_node_from_catalog(type_id)
        viewport.rebuild()
        on_session_changed()

    def on_back(_e: ft.ControlEvent) -> None:
        try:
            studio.collapse_to_parent()
            viewport.rebuild()
            on_session_changed()
            viewport.set_status("Back to parent")
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    def on_undo(_e: ft.ControlEvent) -> None:
        try:
            studio.undo()
            viewport.rebuild()
            on_session_changed()
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    def on_redo(_e: ft.ControlEvent) -> None:
        try:
            studio.redo()
            viewport.rebuild()
            on_session_changed()
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    def on_delete(_e: ft.ControlEvent) -> None:
        try:
            studio.delete_selection()
            viewport.rebuild()
            on_session_changed()
        except StudioSessionError as exc:
            viewport.set_status(str(exc))

    def on_save(_e: ft.ControlEvent) -> None:
        studio.mark_saved()
        paint_chrome()
        viewport.set_status("Marked saved (adapter save in Plan 006)")

    search.on_change = refresh_library
    refresh_library()
    paint_chrome()

    library_panel = ft.Container(
        width=220,
        bgcolor=Tokens.surface,
        padding=Tokens.space_sm,
        border=ft.Border.only(right=ft.BorderSide(1, Tokens.border)),
        content=ft.Column(
            expand=True,
            controls=[
                ft.Text("Node library", size=14, weight=ft.FontWeight.W_600, color=Tokens.text),
                search,
                library_list,
            ],
        ),
    )

    toolbar = ft.Container(
        bgcolor=Tokens.surface,
        padding=ft.Padding.symmetric(horizontal=Tokens.space_sm, vertical=4),
        border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
        content=ft.Row(
            controls=[
                ft.TextButton(content="Back", on_click=on_back),
                crumb,
                ft.Container(expand=True),
                dirty,
                selected,
                ft.TextButton(content="Undo", on_click=on_undo),
                ft.TextButton(content="Redo", on_click=on_redo),
                ft.TextButton(content="Delete", on_click=on_delete),
                ft.TextButton(content="Save", on_click=on_save),
            ],
        ),
    )

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            toolbar,
            ft.Row(
                expand=True,
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    library_panel,
                    ft.Column(
                        expand=True,
                        spacing=0,
                        controls=[
                            viewport.root,
                            ft.Container(
                                padding=Tokens.space_sm,
                                bgcolor=Tokens.surface,
                                content=viewport.status_text,
                            ),
                        ],
                    ),
                    inspector.root,
                ],
            ),
        ],
    )
