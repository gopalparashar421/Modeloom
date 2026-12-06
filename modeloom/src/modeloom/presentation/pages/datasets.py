"""Datasets page — metadata list, stub preview, register dialog (Plan 006 M2)."""

from __future__ import annotations

import contextlib

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.commands import CommandRegistry, build_default_registry
from modeloom.application.register_dataset import register_dataset, stub_preview_rows
from modeloom.infrastructure.persistence.models import DatasetRecord
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.infrastructure.persistence.seed import DEMO_PROJECT_ID
from modeloom.presentation.pages._layout import list_card_with_row_menu, page_scaffold
from modeloom.presentation.theme import Tokens


def build_datasets_page(
    store: PersistencePort,
    *,
    page: ft.Page,
    registry: CommandRegistry | None = None,
) -> ft.Control:
    list_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO, expand=True)
    reg = registry if registry is not None else build_default_registry()
    menu_status = ft.Text("", size=11, color=Tokens.text_muted)
    preview_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO, expand=True)
    empty_hint = ft.Text(
        "Scratch → train → register a model → deploy — start by registering a dataset path.",
        size=12,
        color=Tokens.text_muted,
    )
    selected: dict[str, DatasetRecord | None] = {"ds": None}

    def _size_label(ds: DatasetRecord) -> str:
        if ds.rows is not None and ds.columns is not None:
            return f"{ds.rows} x {ds.columns}"
        if ds.rows is not None:
            return f"{ds.rows} rows"
        return "size unknown"

    def paint_preview(ds: DatasetRecord | None) -> None:
        if ds is None:
            preview_host.controls = [
                ft.Text("Select a dataset for a stub preview.", color=Tokens.text_muted)
            ]
        else:
            rows = stub_preview_rows(ds)
            if not rows:
                preview_host.controls = [ft.Text("No stub rows.", color=Tokens.text_muted)]
            else:
                headers = list(rows[0].keys())
                preview_host.controls = [
                    ft.Text(
                        f"Stub preview (not file contents) — {ds.name}",
                        size=13,
                        color=Tokens.warn,
                    ),
                    ft.DataTable(
                        columns=[ft.DataColumn(ft.Text(h)) for h in headers],
                        rows=[
                            ft.DataRow(
                                cells=[ft.DataCell(ft.Text(str(r.get(h, "")))) for h in headers]
                            )
                            for r in rows
                        ],
                    ),
                ]
        with contextlib.suppress(RuntimeError):
            preview_host.update()

    def refresh_list() -> None:
        datasets = sorted(store.list_datasets(), key=lambda d: d.name.lower())
        if not datasets:
            list_host.controls = [
                empty_hint,
                ft.Text("No datasets registered yet.", color=Tokens.text_muted),
            ]
        else:

            def _note(msg: str) -> None:
                menu_status.value = msg
                with contextlib.suppress(RuntimeError):
                    menu_status.update()

            list_host.controls = [
                empty_hint,
                *[
                    list_card_with_row_menu(
                        title=d.name + ("  · demo" if d.is_demo else ""),
                        subtitle=f"{d.source or '(no source)'}  ·  {_size_label(d)}",
                        trailing=d.id,
                        row_id=d.id,
                        registry=reg,
                        handlers={
                            "open": lambda rid, _e, ds=d: _select(ds),
                            "copy_id": lambda rid, _e: _note(f"Copied id {rid}"),
                            "rename": lambda rid, _e: _note(f"Rename dataset {rid} (v0.1 stub)"),
                            "duplicate": lambda rid, _e: _note(
                                f"Duplicate dataset {rid} (v0.1 stub)"
                            ),
                            "delete": lambda rid, _e: _note(f"Delete dataset {rid} (v0.1 stub)"),
                        },
                        on_click=lambda _e, ds=d: _select(ds),
                    )
                    for d in datasets
                ],
                menu_status,
            ]
        with contextlib.suppress(RuntimeError):
            list_host.update()

    def _select(ds: DatasetRecord) -> None:
        selected["ds"] = ds
        paint_preview(ds)

    name_field = shad.Input(placeholder="Name", width=280)
    source_field = shad.Input(placeholder="Source / path", width=280)
    rows_field = shad.Input(placeholder="Rows (optional)", width=140)
    cols_field = shad.Input(placeholder="Columns (optional)", width=140)

    def _parse_int(raw: str | None) -> int | None:
        if not raw or not str(raw).strip():
            return None
        try:
            return int(str(raw).strip())
        except ValueError:
            return None

    async def close_dialog(_e: object | None = None) -> None:
        await page.pop_dialog()

    async def submit_register(_e: object) -> None:
        name = getattr(name_field, "value", None) or ""
        source = getattr(source_field, "value", None) or ""
        projects = store.list_projects()
        if not projects:
            await page.pop_dialog()
            return
        project_id = (
            DEMO_PROJECT_ID if any(p.id == DEMO_PROJECT_ID for p in projects) else projects[0].id
        )
        # Adapter save_dataset rejects unknown project_id (FK / PersistenceError).
        register_dataset(
            store,
            name=str(name),
            source=str(source),
            project_id=project_id,
            rows=_parse_int(getattr(rows_field, "value", None)),
            columns=_parse_int(getattr(cols_field, "value", None)),
        )
        await page.pop_dialog()
        refresh_list()

    async def open_register(_e: object) -> None:
        name_field.value = ""
        source_field.value = ""
        rows_field.value = ""
        cols_field.value = ""
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Register dataset"),
            content=ft.Column(
                tight=True,
                spacing=Tokens.space_sm,
                width=320,
                controls=[name_field, source_field, rows_field, cols_field],
            ),
            actions=[
                shad.Button(
                    content="Cancel",
                    variant=shad.ButtonVariant.GHOST,
                    size=shad.ButtonSize.SM,
                    on_click=close_dialog,
                ),
                shad.Button(
                    content="Save",
                    variant=shad.ButtonVariant.PRIMARY,
                    size=shad.ButtonSize.SM,
                    on_click=submit_register,
                ),
            ],
        )
        await page.show_dialog(dialog)

    register_btn = shad.Button(
        content="Register dataset",
        variant=shad.ButtonVariant.PRIMARY,
        size=shad.ButtonSize.SM,
        on_click=open_register,
    )

    body = ft.Row(
        expand=True,
        spacing=Tokens.space_md,
        controls=[
            ft.Container(expand=2, content=list_host),
            ft.Container(
                expand=3,
                bgcolor=Tokens.surface,
                border_radius=8,
                padding=Tokens.space_md,
                content=preview_host,
            ),
        ],
    )

    page_root = page_scaffold(
        "Datasets",
        subtitle="Metadata + path reference; stub preview only in v0.1.",
        toolbar=[register_btn],
        body=body,
    )
    refresh_list()
    paint_preview(None)
    return page_root
