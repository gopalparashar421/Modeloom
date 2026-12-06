"""Deployments (light) — honest seed cards (Plan 006 M4 / 008)."""

from __future__ import annotations

import flet as ft

from modeloom.application.commands import CommandRegistry, build_default_registry
from modeloom.application.deployments import list_deployments
from modeloom.presentation.pages._layout import list_card_with_row_menu, page_scaffold
from modeloom.presentation.theme import Tokens


def build_deployments_page(*, registry: CommandRegistry | None = None) -> ft.Control:
    cards = list_deployments()
    reg = registry if registry is not None else build_default_registry()
    body = ft.Column(
        expand=True,
        spacing=Tokens.space_md,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Text(
                "Local deployment execution arrives in v0.5. Cards below are seed placeholders.",
                color=Tokens.warn,
                size=13,
            ),
            *[
                list_card_with_row_menu(
                    title=c.name,
                    subtitle=(f"{c.status}  ·  {c.endpoint}\nmodel {c.model_id}  ·  {c.framing}"),
                    trailing=c.id,
                    row_id=c.id,
                    registry=reg,
                    handlers={
                        "open": lambda rid, _e: None,
                        "copy_id": lambda rid, _e: None,
                        "rename": lambda rid, _e: None,
                        "duplicate": lambda rid, _e: None,
                        "delete": lambda rid, _e: None,
                    },
                )
                for c in cards
            ],
        ],
    )
    return page_scaffold(
        "Deployments",
        subtitle="No live serve toggles — honesty over theater.",
        body=body,
    )
