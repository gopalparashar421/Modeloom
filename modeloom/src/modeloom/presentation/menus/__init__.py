"""Presentation menus — ContextMenu + keyboard bindings over the command registry."""

from modeloom.presentation.menus.bindings import bind_page_shortcuts, shortcut_string
from modeloom.presentation.menus.items import popup_items_for
from modeloom.presentation.menus.wrap import wrap_context_menu, wrap_row_menu

__all__ = [
    "bind_page_shortcuts",
    "popup_items_for",
    "shortcut_string",
    "wrap_context_menu",
    "wrap_row_menu",
]
