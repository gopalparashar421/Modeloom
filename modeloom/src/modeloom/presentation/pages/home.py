"""Home / Projects — recents, template gallery, New Project (Plan 006 M1)."""

from __future__ import annotations

import contextlib
from collections.abc import Callable

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.create_project import create_empty_project
from modeloom.application.open_project import open_project
from modeloom.application.open_template import open_template
from modeloom.application.run_analytics import recent_activity_points
from modeloom.application.studio_session import StudioSession
from modeloom.domain.templates import list_templates
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.pages._layout import list_card, page_scaffold
from modeloom.presentation.theme import Tokens

OpenStudio = Callable[[StudioSession], None]


def build_home_page(store: PersistencePort, *, open_studio: OpenStudio) -> ft.Control:
    projects_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO)
    gallery_host = ft.Column(spacing=Tokens.space_sm, scroll=ft.ScrollMode.AUTO)

    def refresh_projects() -> None:
        projects = sorted(store.list_projects(), key=lambda p: p.name.lower())
        if not projects:
            projects_host.controls = [
                ft.Text(
                    "No projects yet — open a starter or create a new one.",
                    color=Tokens.text_muted,
                )
            ]
        else:
            projects_host.controls = [
                list_card(
                    title=p.name + ("  · demo" if p.is_demo else ""),
                    subtitle=p.id,
                    trailing="Open",
                    on_click=lambda _e, pid=p.id: _open_existing(pid),
                )
                for p in projects
            ]
        with contextlib.suppress(RuntimeError):
            projects_host.update()

    def refresh_gallery() -> None:
        gallery_host.controls = [
            list_card(
                title=t.title,
                subtitle=f"{t.discipline.upper()} — {t.description}",
                trailing="Open",
                on_click=lambda _e, tid=t.id: _open_template(tid),
            )
            for t in list_templates()
        ]
        with contextlib.suppress(RuntimeError):
            gallery_host.update()

    def _open_existing(project_id: str) -> None:
        open_studio(open_project(store, project_id))

    def _open_template(template_id: str) -> None:
        session = open_template(store, template_id)
        refresh_projects()
        open_studio(session)

    def _new_project(_e: object) -> None:
        session = create_empty_project(store)
        refresh_projects()
        open_studio(session)

    new_btn = shad.Button(
        content="New Project",
        variant=shad.ButtonVariant.PRIMARY,
        size=shad.ButtonSize.SM,
        on_click=_new_project,
    )

    activity = recent_activity_points(store.list_runs(), limit=5)
    if activity:
        activity_block: ft.Control = ft.Column(
            spacing=2,
            tight=True,
            controls=[
                ft.Text(
                    "Recent run activity (list, simulated)", size=16, weight=ft.FontWeight.W_600
                ),
                *[
                    ft.Text(
                        f"{a['name']} · {a['status']} · acc {a['accuracy']:.2f}",
                        size=12,
                        color=Tokens.text_muted,
                    )
                    for a in activity
                ],
            ],
        )
    else:
        activity_block = ft.Text(
            "No recent run activity yet — simulate a run from Studio.",
            size=12,
            color=Tokens.text_muted,
        )

    body = ft.Column(
        expand=True,
        spacing=Tokens.space_lg,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            activity_block,
            ft.Text("Recent projects", size=16, weight=ft.FontWeight.W_600),
            projects_host,
            ft.Text("Starter templates", size=16, weight=ft.FontWeight.W_600),
            gallery_host,
        ],
    )

    page = page_scaffold(
        "Home",
        subtitle="Projects persist on this machine — open a starter or start blank.",
        toolbar=[new_btn],
        body=body,
    )
    refresh_projects()
    refresh_gallery()
    return page
