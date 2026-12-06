"""Settings shell — General, Backend health, Dependencies (Plan 006 M5 / Plan 009)."""

from __future__ import annotations

import contextlib

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.application.general_settings import (
    load_general_settings,
    save_general_settings,
)
from modeloom.application.pack_install import backend_health_items
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.pages._layout import page_scaffold
from modeloom.presentation.settings.dependencies import build_dependencies_panel
from modeloom.presentation.theme import Tokens


def build_settings_page(
    store: PersistencePort,
    health: BackendHealth,
    *,
    page: ft.Page | None = None,
    dependencies_slot: ft.Control | None = None,
) -> ft.Control:
    settings = load_general_settings(store)
    confirm_switch = shad.Switch(
        label="Confirm before delete",
        value=bool(settings.get("confirm_before_delete", True)),
    )
    status_text = ft.Text("", size=12, color=Tokens.ok)

    def on_confirm_change(_e: object) -> None:
        save_general_settings(
            store,
            {"confirm_before_delete": bool(getattr(confirm_switch, "value", True))},
        )
        status_text.value = "Saved"
        status_text.color = Tokens.ok
        with contextlib.suppress(RuntimeError):
            status_text.update()

    confirm_switch.on_change = on_confirm_change

    items = backend_health_items(health)
    unhealthy = health.status is not BackendStatus.READY
    health_rows: list[ft.Control] = [
        ft.Text(
            f"App status: {health.status.value}"
            + (" — not a soft explore mode (ADR-007)" if unhealthy else ""),
            weight=ft.FontWeight.W_600,
            color=Tokens.danger if unhealthy else Tokens.ok,
        ),
    ]
    for item in items:
        color = Tokens.ok if item.ok else Tokens.danger
        if item.id == "workers":
            color = Tokens.warn
        health_rows.append(
            ft.Column(
                spacing=2,
                tight=True,
                controls=[
                    ft.Text(
                        f"{item.title}: {'ok' if item.ok else 'needs attention'}",
                        color=color,
                        weight=ft.FontWeight.W_500,
                    ),
                    ft.Text(item.detail, size=12, color=Tokens.text_muted),
                    ft.Text(
                        item.fix_hint,
                        size=11,
                        color=Tokens.warn if not item.ok else Tokens.text_muted,
                    ),
                ],
            )
        )
    health_rows.append(
        ft.Text(
            "Health is live from probes — never persisted in app_state. "
            "Redis/Postgres are not pip packs.",
            size=11,
            color=Tokens.warn,
        )
    )
    backend_block = ft.Column(spacing=Tokens.space_sm, tight=True, controls=health_rows)

    deps = dependencies_slot or build_dependencies_panel(store, page=page)

    body = ft.Column(
        expand=True,
        spacing=Tokens.space_lg,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            shad.Card(
                content=ft.Container(
                    padding=Tokens.space_md,
                    content=ft.Column(
                        spacing=Tokens.space_sm,
                        controls=[
                            ft.Text("General", size=16, weight=ft.FontWeight.W_600),
                            confirm_switch,
                            status_text,
                        ],
                    ),
                )
            ),
            shad.Card(
                content=ft.Container(
                    padding=Tokens.space_md,
                    content=ft.Column(
                        spacing=Tokens.space_sm,
                        controls=[
                            ft.Text("Backend", size=16, weight=ft.FontWeight.W_600),
                            backend_block,
                        ],
                    ),
                )
            ),
            shad.Card(
                content=ft.Container(
                    padding=Tokens.space_md,
                    content=ft.Column(
                        spacing=Tokens.space_sm,
                        controls=[
                            ft.Text("Dependencies", size=16, weight=ft.FontWeight.W_600),
                            deps,
                        ],
                    ),
                )
            ),
        ],
    )
    return page_scaffold(
        "Settings",
        subtitle="General prefs + curated packs (simulated install in v0.1).",
        body=body,
    )
