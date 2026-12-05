"""Build top menubar from menu stubs (Plan 011 Phase B).

Uses Flet ``MenuBar`` (overlay submenus). ``flet_shadcn_ui.Menubar`` lays
submenu items in-flow and inflated the shell banner by ~200px (half-page gap).
"""

from __future__ import annotations

import flet as ft

from modeloom.presentation.menu_stubs import MenuStub
from modeloom.presentation.theme import Tokens


def build_menubar(stubs: tuple[MenuStub, ...] | list[MenuStub]) -> ft.MenuBar:
    controls: list[ft.Control] = []
    for menu in stubs:
        children = [
            ft.MenuItemButton(
                content=ft.Text(item.label, color=Tokens.text_muted),
                disabled=True,
            )
            for item in menu.items
        ]
        controls.append(
            ft.SubmenuButton(
                content=ft.Text(menu.label, color=Tokens.text),
                controls=children,
                style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=10, vertical=4)),
            )
        )
    return ft.MenuBar(
        style=ft.MenuStyle(
            bgcolor=Tokens.surface,
            elevation=0,
            padding=0,
        ),
        controls=controls,
    )
