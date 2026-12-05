"""App shell: nav, routing, backend banner, placeholder pages."""

from __future__ import annotations

import flet as ft

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.presentation.routes import ROUTE_LABELS, AppRoute
from modeloom.presentation.studio.page import build_studio_page
from modeloom.presentation.theme import Tokens


def _placeholder(title: str) -> ft.Control:
    return ft.Container(
        expand=True,
        padding=Tokens.space_lg,
        content=ft.Column(
            controls=[
                ft.Text(title, size=22, weight=ft.FontWeight.W_600, color=Tokens.text),
                ft.Text(
                    "Placeholder — feature plan will fill this page.",
                    color=Tokens.text_muted,
                ),
            ]
        ),
    )


def _page_for(route: AppRoute) -> ft.Control:
    if route is AppRoute.STUDIO:
        return build_studio_page()
    return _placeholder(ROUTE_LABELS[route])


def build_shell(page: ft.Page, health: BackendHealth) -> None:
    page.title = "Modeloom"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = Tokens.bg
    page.padding = 0

    content_host = ft.Container(expand=True, content=_page_for(AppRoute.HOME))
    banner = ft.Container(
        bgcolor=Tokens.surface,
        padding=Tokens.space_sm,
        border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
        content=ft.Text("", color=Tokens.text_muted, size=12),
    )

    def paint_banner() -> None:
        color = {
            BackendStatus.READY: Tokens.ok,
            BackendStatus.STARTING: Tokens.warn,
            BackendStatus.UNHEALTHY: Tokens.danger,
        }[health.status]
        banner.content = ft.Text(
            f"Backend: {health.status.value} — {health.detail}",
            color=color,
            size=12,
        )
        banner.update()

    def go(route: AppRoute) -> None:
        page.route = route.value
        content_host.content = _page_for(route)
        content_host.update()
        page.update()

    nav_items = [
        ft.TextButton(
            content=label,
            on_click=lambda _e, r=route: go(r),
            style=ft.ButtonStyle(color=Tokens.text),
        )
        for route, label in ROUTE_LABELS.items()
    ]

    rail = ft.Container(
        width=Tokens.nav_width,
        bgcolor=Tokens.surface,
        padding=Tokens.space_md,
        border=ft.Border.only(right=ft.BorderSide(1, Tokens.border)),
        content=ft.Column(
            controls=[
                ft.Text("Modeloom", size=18, weight=ft.FontWeight.W_700, color=Tokens.accent),
                ft.Divider(color=Tokens.border),
                *nav_items,
            ]
        ),
    )

    def on_route_change(_e: ft.RouteChangeEvent) -> None:
        route = AppRoute.HOME
        for candidate in AppRoute:
            if page.route == candidate.value:
                route = candidate
                break
        content_host.content = _page_for(route)
        content_host.update()

    page.on_route_change = on_route_change
    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                banner,
                ft.Row(
                    expand=True,
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[rail, content_host],
                ),
            ],
        )
    )
    paint_banner()
    if not page.route or page.route == "/":
        # sync helper — push_route is async and must not be called bare from main()
        page.navigate(AppRoute.HOME.value)
