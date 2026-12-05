"""App shell: nav, routing, health icon, menu stubs, page host."""

from __future__ import annotations

import contextlib

import flet as ft

from modeloom.application.backend_health import BackendHealth
from modeloom.presentation.health_chrome import health_icon_view
from modeloom.presentation.menu_stubs import MENU_STUBS
from modeloom.presentation.routes import ROUTE_LABELS, AppRoute, resolve_app_route
from modeloom.presentation.studio.page import build_studio_page
from modeloom.presentation.theme import Tokens

_COLOR_BY_KEY = {
    "ok": Tokens.ok,
    "warn": Tokens.warn,
    "danger": Tokens.danger,
}

_ICON_BY_NAME = {
    "CHECK_CIRCLE": ft.Icons.CHECK_CIRCLE,
    "HOURGLASS_EMPTY": ft.Icons.HOURGLASS_EMPTY,
    "ERROR": ft.Icons.ERROR,
}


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


def _build_menu_bar() -> ft.Control:
    buttons: list[ft.Control] = []
    for menu in MENU_STUBS:
        buttons.append(
            ft.PopupMenuButton(
                content=ft.Text(menu.label, color=Tokens.text, size=13),
                items=[
                    ft.PopupMenuItem(
                        content=item.label,
                        disabled=item.disabled,
                    )
                    for item in menu.items
                ],
                menu_position=ft.PopupMenuPosition.UNDER,
            )
        )
    return ft.Row(spacing=4, controls=buttons)


def build_shell(page: ft.Page, health: BackendHealth) -> None:
    page.title = "Modeloom"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = Tokens.bg
    page.padding = 0

    content_host = ft.Container(expand=True, content=_page_for(AppRoute.HOME))
    health_icon = ft.Icon(
        ft.Icons.HOURGLASS_EMPTY,
        color=Tokens.warn,
        size=18,
        tooltip="Checking backend…",
    )
    banner = ft.Container(
        bgcolor=Tokens.surface,
        padding=ft.Padding.symmetric(horizontal=Tokens.space_sm, vertical=4),
        border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                _build_menu_bar(),
                ft.Container(
                    content=health_icon,
                    padding=ft.Padding.symmetric(horizontal=Tokens.space_sm, vertical=4),
                ),
            ],
        ),
    )

    def paint_health() -> None:
        view = health_icon_view(health.status, detail=health.detail)
        health_icon.icon = _ICON_BY_NAME[view.icon_name]
        health_icon.color = _COLOR_BY_KEY[view.color_key]
        health_icon.tooltip = view.tooltip
        with contextlib.suppress(RuntimeError):
            health_icon.update()

    def go(route: AppRoute) -> None:
        # Option A: push browser history — do not assign read-only page.route.
        page.navigate(route.value)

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
        route = resolve_app_route(page.route)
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
    paint_health()
    if not page.route or page.route == "/":
        page.navigate(AppRoute.HOME.value)
    else:
        content_host.content = _page_for(resolve_app_route(page.route))
