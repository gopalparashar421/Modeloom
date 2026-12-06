"""ContextMenu wrappers — one content control per surface (ADR-009)."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from modeloom.application.commands import CommandContext, CommandRegistry
from modeloom.domain.commands import CommandTarget
from modeloom.presentation.menus.items import popup_items_for


def wrap_context_menu(
    content: ft.Control,
    *,
    registry: CommandRegistry,
    make_context: Callable[[], CommandContext],
    on_command: Callable[[str], None],
    left: float | None = None,
    top: float | None = None,
) -> ft.ContextMenu:
    """Wrap ``content`` with a right-click menu built fresh from the registry.

    Callers that need current enablement must rebuild the wrapper (e.g. canvas
    ``rebuild()``) — items are not cached across opens via a refresh hook.
    """
    return ft.ContextMenu(
        content=content,
        secondary_items=popup_items_for(
            registry,
            make_context(),
            on_command=on_command,
        ),
        left=left,
        top=top,
    )


def wrap_row_menu(
    content: ft.Control,
    *,
    registry: CommandRegistry,
    row_id: str,
    handlers: dict,
    on_after: Callable[[], None] | None = None,
) -> ft.ContextMenu:
    """Right-click menu for list/card rows (Home, Datasets, …)."""

    def make_context() -> CommandContext:
        return CommandContext(
            target=CommandTarget.ROW,
            extras={"row_id": row_id, "handlers": handlers},
        )

    def on_command(command_id: str) -> None:
        registry.execute(command_id, make_context())
        if on_after is not None:
            on_after()

    return wrap_context_menu(
        content,
        registry=registry,
        make_context=make_context,
        on_command=on_command,
    )
