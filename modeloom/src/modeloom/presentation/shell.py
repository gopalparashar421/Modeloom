"""App shell: shadcn chrome, navigate routing, health icon, page host."""

from __future__ import annotations

import contextlib

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.backend_health import BackendHealth
from modeloom.application.commands import CommandHost
from modeloom.application.studio_session import StudioSession
from modeloom.domain.commands import CommandTarget
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.presentation.health_chrome import (
    health_icon_view,
    semantics_chrome_enabled,
    semantics_toggle_tooltip,
)
from modeloom.presentation.menus.bindings import bind_page_shortcuts
from modeloom.presentation.pages import (
    build_datasets_page,
    build_deployments_page,
    build_experiments_page,
    build_home_page,
    build_registry_page,
    build_settings_page,
)
from modeloom.presentation.routes import ROUTE_LABELS, AppRoute, resolve_app_route
from modeloom.presentation.shadcn_menus import build_menubar
from modeloom.presentation.studio.page import build_studio_page
from modeloom.presentation.studio.run_chrome import empty_run_state
from modeloom.presentation.theme import Tokens

_COLOR_BY_KEY = {
    "ok": Tokens.ok,
    "warn": Tokens.warn,
    "danger": Tokens.danger,
}

_LUCIDE_BY_NAME = {
    "CIRCLE_CHECK": shad.LucideIcons.CIRCLE_CHECK,
    "HOURGLASS": shad.LucideIcons.HOURGLASS,
    "CIRCLE_X": shad.LucideIcons.CIRCLE_X,
}

_NAV_ICONS: dict[AppRoute, object] = {
    AppRoute.HOME: shad.LucideIcons.HOUSE,
    AppRoute.STUDIO: shad.LucideIcons.LAYOUT_DASHBOARD,
    AppRoute.DATASETS: shad.LucideIcons.DATABASE,
    AppRoute.EXPERIMENTS: shad.LucideIcons.FLASK_CONICAL,
    AppRoute.REGISTRY: shad.LucideIcons.BOX,
    AppRoute.DEPLOYMENTS: shad.LucideIcons.ROCKET,
    AppRoute.SETTINGS: shad.LucideIcons.SETTINGS,
}


def build_shell(
    page: ft.Page,
    health: BackendHealth,
    store: PersistencePort,
) -> None:
    page.title = "Modeloom"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = Tokens.bg
    page.padding = 0
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.START

    # No ShadTheme ancestor for the shell tree:
    # - Theme(expand=True) as a Column child stole the top half of the page
    # - Theme(expand=True) as a Row child stole horizontal space from Studio
    # - Theme around InteractiveViewer broke Stack positioning (edges bleed)
    # Shadcn controls still use SLATE dark via page.theme_mode (package default).
    # Menubar is ft.MenuBar — shad.Menubar laid submenus in-flow (~200px gap).

    studio_session: dict[str, StudioSession | None] = {"session": None}
    run_state: dict = empty_run_state()
    # One registry for the whole app (menubar, Studio, list pages, shortcuts).
    command_host = CommandHost()
    command_host.extras["run_state"] = run_state

    def open_studio(session: StudioSession) -> None:
        studio_session["session"] = session
        command_host.set_session(session)
        page.navigate(AppRoute.STUDIO.value)

    def _menubar_context():
        return command_host.context(CommandTarget.GLOBAL)

    def _page_for(route: AppRoute) -> ft.Control:
        if route is AppRoute.HOME:
            return build_home_page(
                store,
                open_studio=open_studio,
                registry=command_host.registry,
            )
        if route is AppRoute.STUDIO:
            return build_studio_page(
                session=studio_session["session"],
                store=store,
                health=health,
                run_state=run_state,
                page=page,
                command_host=command_host,
            )
        if route is AppRoute.DATASETS:
            return build_datasets_page(store, page=page, registry=command_host.registry)
        if route is AppRoute.REGISTRY:
            return build_registry_page(store, registry=command_host.registry)
        if route is AppRoute.DEPLOYMENTS:
            return build_deployments_page(registry=command_host.registry)
        if route is AppRoute.SETTINGS:
            return build_settings_page(store, health, page=page)
        if route is AppRoute.EXPERIMENTS:
            sess = studio_session["session"]
            return build_experiments_page(
                store,
                project_id=sess.project_id if sess is not None else None,
                registry=command_host.registry,
            )
        return shad.Card(
            content=ft.Container(
                expand=True,
                padding=Tokens.space_lg,
                content=ft.Text(ROUTE_LABELS[route], size=22, weight=ft.FontWeight.W_600),
            )
        )

    content_host = ft.Container(
        expand=True,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        content=_page_for(AppRoute.HOME),
    )
    health_icon = ft.Icon(
        shad.LucideIcons.HOURGLASS,
        color=Tokens.warn,
        size=18,
    )
    tooltip_host = shad.Tooltip(content=health_icon, message="Checking backend…")
    banner_trailing: list[ft.Control] = []

    if semantics_chrome_enabled():
        semantics_btn = shad.IconButton(
            icon=shad.LucideIcons.ACCESSIBILITY,
            variant=shad.ButtonVariant.GHOST,
            icon_size=18,
            color=Tokens.text_muted,
            tooltip=semantics_toggle_tooltip(active=False),
        )

        def paint_semantics() -> None:
            active = bool(page.show_semantics_debugger)
            semantics_btn.color = Tokens.accent if active else Tokens.text_muted
            semantics_btn.tooltip = semantics_toggle_tooltip(active=active)
            with contextlib.suppress(RuntimeError):
                semantics_btn.update()

        def toggle_semantics(_e: object | None = None) -> None:
            page.show_semantics_debugger = not page.show_semantics_debugger
            paint_semantics()
            with contextlib.suppress(RuntimeError):
                page.update()

        semantics_btn.on_click = toggle_semantics
        banner_trailing.append(semantics_btn)

    banner_trailing.append(tooltip_host)

    def paint_health() -> None:
        view = health_icon_view(health.status, detail=health.detail)
        health_icon.icon = _LUCIDE_BY_NAME[view.icon_name]
        health_icon.color = _COLOR_BY_KEY[view.color_key]
        tooltip_host.message = view.tooltip
        with contextlib.suppress(RuntimeError):
            health_icon.update()
            tooltip_host.update()

    def go(route: AppRoute) -> None:
        page.navigate(route.value)

    nav_routes = list(ROUTE_LABELS.keys())
    drawer_open = False

    def _sync_drawer_selection(route: AppRoute) -> None:
        with contextlib.suppress(ValueError):
            drawer.selected_index = nav_routes.index(route)
        with contextlib.suppress(RuntimeError):
            drawer.update()

    async def on_drawer_change(e: ft.Event[ft.NavigationDrawer]) -> None:
        nonlocal drawer_open
        idx = e.control.selected_index
        if 0 <= idx < len(nav_routes):
            go(nav_routes[idx])
        await page.close_drawer()
        drawer_open = False

    def on_drawer_dismiss(_e: object) -> None:
        nonlocal drawer_open
        drawer_open = False

    drawer = ft.NavigationDrawer(
        bgcolor=Tokens.surface,
        width=Tokens.nav_width,
        on_change=on_drawer_change,
        on_dismiss=on_drawer_dismiss,
        controls=[
            ft.Container(
                padding=ft.Padding.only(left=16, right=16, top=16, bottom=8),
                content=ft.Text(
                    "Modeloom",
                    size=18,
                    weight=ft.FontWeight.W_700,
                    color=Tokens.accent,
                ),
            ),
            ft.Divider(color=Tokens.border),
            *[
                ft.NavigationDrawerDestination(
                    label=label,
                    icon=_NAV_ICONS[route],
                )
                for route, label in ROUTE_LABELS.items()
            ],
        ],
    )
    page.drawer = drawer

    async def toggle_drawer(_e: object) -> None:
        nonlocal drawer_open
        if drawer_open:
            await page.close_drawer()
            drawer_open = False
        else:
            await page.show_drawer()
            drawer_open = True

    nav_btn = shad.IconButton(
        icon=shad.LucideIcons.MENU,
        variant=shad.ButtonVariant.GHOST,
        icon_size=18,
        color=Tokens.text,
        tooltip="Open navigation",
        on_click=toggle_drawer,
    )

    banner = ft.Container(
        bgcolor=Tokens.surface,
        padding=ft.Padding.symmetric(horizontal=Tokens.space_sm, vertical=4),
        height=40,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        border=ft.Border.only(bottom=ft.BorderSide(1, Tokens.border)),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=Tokens.space_sm,
                    tight=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        nav_btn,
                        build_menubar(
                            registry=command_host.registry,
                            make_context=_menubar_context,
                            on_after=command_host.notify_ui,
                        ),
                    ],
                ),
                ft.Row(
                    spacing=Tokens.space_sm,
                    tight=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=banner_trailing,
                ),
            ],
        ),
    )

    def on_route_change(_e: ft.RouteChangeEvent) -> None:
        route = resolve_app_route(page.route)
        if route is not AppRoute.STUDIO:
            # Clear Studio UI callback when leaving so menubar doesn't touch a dead viewport.
            command_host.set_ui_callback(None)
        content_host.content = _page_for(route)
        _sync_drawer_selection(route)
        content_host.update()

    page.on_route_change = on_route_change

    # Shortcuts once for the whole app (Studio sets session/hooks on the same host).
    bind_page_shortcuts(
        page,
        registry=command_host.registry,
        make_context=lambda: command_host.context(CommandTarget.GLOBAL),
        on_dispatched=lambda _sc: command_host.notify_ui(),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                banner,
                content_host,
            ],
        )
    )

    # ADR-009: construct so Service auto-registers with page._services, then disable
    # on connect (and immediately) so the browser menu cannot overlap Flet ContextMenu.
    browser_context_menu = ft.BrowserContextMenu()

    async def _disable_browser_context_menu(_e: object | None = None) -> None:
        with contextlib.suppress(Exception):
            await browser_context_menu.disable()

    page.run_task(_disable_browser_context_menu)
    previous_connect = page.on_connect

    def on_connect(e: object) -> None:
        if previous_connect is not None:
            previous_connect(e)
        page.run_task(_disable_browser_context_menu)

    page.on_connect = on_connect

    paint_health()
    if not page.route or page.route == "/":
        page.navigate(AppRoute.HOME.value)
    else:
        route = resolve_app_route(page.route)
        content_host.content = _page_for(route)
        _sync_drawer_selection(route)
