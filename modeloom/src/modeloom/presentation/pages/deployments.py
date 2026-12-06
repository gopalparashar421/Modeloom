"""Deployments (light) — honest seed cards (Plan 006 M4)."""

from __future__ import annotations

import flet as ft

from modeloom.application.deployments import list_deployments
from modeloom.presentation.pages._layout import list_card, page_scaffold
from modeloom.presentation.theme import Tokens


def build_deployments_page() -> ft.Control:
    cards = list_deployments()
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
                list_card(
                    title=c.name,
                    subtitle=(f"{c.status}  ·  {c.endpoint}\nmodel {c.model_id}  ·  {c.framing}"),
                    trailing=c.id,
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
