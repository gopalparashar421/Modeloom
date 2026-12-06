"""Settings shell — General, Backend health, Dependencies host (Plan 006 M5)."""

from __future__ import annotations

import contextlib

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.backend_health import BackendHealth
from modeloom.application.general_settings import (
    load_general_settings,
    save_general_settings,
)
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.pages._layout import page_scaffold
from modeloom.presentation.theme import Tokens


def build_settings_page(
    store: PersistencePort,
    health: BackendHealth,
    *,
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

    pg = "ok" if health.postgres_ok else "down"
    rd = "ok" if health.redis_ok else "down"
    backend_block = ft.Column(
        spacing=Tokens.space_sm,
        tight=True,
        controls=[
            ft.Text(f"Status: {health.status.value}", weight=ft.FontWeight.W_600),
            ft.Text(f"Postgres: {pg}"),
            ft.Text(f"Redis: {rd}"),
            ft.Text(health.detail, size=12, color=Tokens.text_muted),
            ft.Text(
                "Health is live from probes — never persisted in app_state.",
                size=11,
                color=Tokens.warn,
            ),
        ],
    )

    deps = dependencies_slot or ft.Text(
        "Dependencies pack UI arrives in Plan 009.",
        color=Tokens.text_muted,
        size=13,
    )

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
        subtitle="General prefs persist; pack install state is Plan 009.",
        body=body,
    )
