"""Build Flet PopupMenuItem lists from the command registry."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from modeloom.application.commands import CommandContext, CommandRegistry, menu_item_label
from modeloom.presentation.theme import Tokens


def popup_items_for(
    registry: CommandRegistry,
    ctx: CommandContext,
    *,
    on_command: Callable[[str], None],
) -> list[ft.PopupMenuItem]:
    """Fresh items for ``ctx`` — call immediately before menu open / rebuild."""
    items: list[ft.PopupMenuItem] = []
    for entry in registry.menu_entries(ctx):
        label = menu_item_label(entry)
        if entry.shortcut:
            label = f"{label}    {entry.shortcut}"
        cid = entry.command_id
        enabled = entry.enabled
        items.append(
            ft.PopupMenuItem(
                content=ft.Text(
                    label,
                    color=Tokens.text if enabled else Tokens.text_muted,
                    size=13,
                ),
                disabled=not enabled,
                on_click=(lambda _e, command_id=cid: on_command(command_id)) if enabled else None,
            )
        )
    return items
