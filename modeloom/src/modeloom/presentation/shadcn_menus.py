"""Build top menubar from stubs + live command registry (Plan 008).

Uses Flet ``MenuBar`` (overlay submenus). ``flet_shadcn_ui.Menubar`` lays
submenu items in-flow and inflated the shell banner by ~200px (half-page gap).
"""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from modeloom.application.commands import CommandContext, CommandRegistry
from modeloom.domain.commands import CommandTarget
from modeloom.presentation.menu_stubs import MENU_STUBS, MenuStub
from modeloom.presentation.theme import Tokens

# Menubar sections driven by the registry (labels stay discoverable).
_REGISTRY_MENUS: dict[str, tuple[str, ...]] = {
    "Edit": ("edit.undo", "edit.redo", "edit.delete"),
    "View": ("canvas.zoom_fit",),
    "Run": ("run.pipeline", "run.cancel"),
}


def build_menubar(
    stubs: tuple[MenuStub, ...] | list[MenuStub] | None = None,
    *,
    registry: CommandRegistry | None = None,
    make_context: Callable[[], CommandContext] | None = None,
    on_after: Callable[[], None] | None = None,
) -> ft.MenuBar:
    source = stubs if stubs is not None else MENU_STUBS
    controls: list[ft.Control] = []
    for menu in source:
        ids = _REGISTRY_MENUS.get(menu.label)
        if registry is not None and make_context is not None and ids is not None:
            children = _registry_menu_items(registry, make_context, ids, on_after=on_after)
        else:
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


def _registry_menu_items(
    registry: CommandRegistry,
    make_context: Callable[[], CommandContext],
    command_ids: tuple[str, ...],
    *,
    on_after: Callable[[], None] | None = None,
) -> list[ft.Control]:
    items: list[ft.Control] = []
    for cid in command_ids:
        cmd = registry.get(cid)

        def _click(
            _e: object,
            command_id: str = cid,
            registered=cmd,
        ) -> None:
            base = make_context()
            kinds = registered.definition.target_kinds
            target = CommandTarget.GLOBAL if CommandTarget.GLOBAL in kinds else kinds[0]
            ctx = CommandContext(
                target=target,
                session=base.session,
                extras=base.extras,
            )
            ok, _reason = registered.enabled(ctx)
            if not ok:
                return
            registered.execute(ctx)
            if on_after is not None:
                on_after()

        label = cmd.definition.label
        if cmd.definition.shortcut:
            label = f"{label}    {cmd.definition.shortcut}"
        items.append(
            ft.MenuItemButton(
                content=ft.Text(label, color=Tokens.text),
                on_click=_click,
            )
        )
    return items
