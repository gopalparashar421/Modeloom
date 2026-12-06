"""Model Registry — list + lineage drawer from stored fields (Plan 006 M3 / H-002)."""

from __future__ import annotations

import contextlib
import json

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.commands import CommandRegistry, build_default_registry
from modeloom.application.model_lineage import model_lineage_fields
from modeloom.infrastructure.persistence.models import ModelRecord
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.pages._layout import list_card_with_row_menu, page_scaffold
from modeloom.presentation.theme import Tokens


def build_registry_page(
    store: PersistencePort,
    *,
    registry: CommandRegistry | None = None,
) -> ft.Control:
    list_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO, expand=True)
    detail_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO, expand=True)
    reg = registry if registry is not None else build_default_registry()

    def paint_detail(model: ModelRecord | None) -> None:
        if model is None:
            detail_host.controls = [
                ft.Text("Select a model to see lineage.", color=Tokens.text_muted)
            ]
        else:
            lineage = model_lineage_fields(store, model)
            params = lineage.get("params_summary") or {}
            detail_host.controls = [
                ft.Text(lineage["name"], size=18, weight=ft.FontWeight.W_600),
                ft.Text(f"ID: {lineage['model_id']}", color=Tokens.text_muted, size=12),
                ft.Text(f"Version: {lineage['version']}"),
                ft.Text(f"Framework: {lineage['framework'] or '—'}"),
                ft.Text(f"Status: {lineage['status']}"),
                ft.Text(f"Source run: {lineage['source_run_id'] or '—'}"),
                ft.Text(f"Dataset: {lineage['dataset_id'] or '—'}"),
                ft.Text(f"Project: {lineage['project_id']}"),
                ft.Text("Params summary", size=13, weight=ft.FontWeight.W_600),
                ft.Text(
                    json.dumps(params, indent=2) if params else "{}",
                    size=12,
                    color=Tokens.text_muted,
                    font_family="monospace",
                ),
                ft.Text(
                    "Render-only — sim runs write models via Plan 007.",
                    size=11,
                    color=Tokens.warn,
                ),
            ]
        with contextlib.suppress(RuntimeError):
            detail_host.update()

    def _select(model: ModelRecord) -> None:
        paint_detail(model)

    models = sorted(store.list_models(), key=lambda m: m.name.lower())
    if not models:
        list_host.controls = [ft.Text("No registered models yet.", color=Tokens.text_muted)]
    else:
        list_host.controls = [
            list_card_with_row_menu(
                title=m.name + ("  · demo" if m.is_demo else ""),
                subtitle=(
                    f"v{m.version}  ·  {m.framework or '—'}  ·  "
                    f"run {m.source_run_id or '—'}  ·  {m.status}"
                ),
                trailing=m.id,
                row_id=m.id,
                registry=reg,
                handlers={
                    "open": lambda rid, _e, model=m: _select(model),
                    "copy_id": lambda rid, _e: None,
                    "rename": lambda rid, _e: None,
                    "duplicate": lambda rid, _e: None,
                    "delete": lambda rid, _e: None,
                },
                on_click=lambda _e, model=m: _select(model),
            )
            for m in models
        ]
    paint_detail(None)

    body = ft.Row(
        expand=True,
        spacing=Tokens.space_md,
        controls=[
            ft.Container(expand=2, content=list_host),
            shad.Card(
                content=ft.Container(
                    expand=True,
                    padding=Tokens.space_md,
                    width=360,
                    content=detail_host,
                )
            ),
        ],
    )
    return page_scaffold(
        "Model Registry",
        subtitle="Lineage from stored adapter fields only.",
        body=body,
    )
