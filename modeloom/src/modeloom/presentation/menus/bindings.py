"""Keyboard shortcut dispatch from Page.on_keyboard_event."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from modeloom.application.commands import CommandContext, CommandRegistry

_BOUND_FLAG = "_modeloom_shortcuts_bound"


def shortcut_string(e: ft.KeyboardEvent) -> str | None:
    """Map a Flet keyboard event to a registry shortcut like ``Ctrl+Z``."""
    key = (e.key or "").strip()
    if not key:
        return None
    # Ignore bare modifier presses.
    if key.lower() in {"control", "ctrl", "shift", "alt", "meta", "cmd"}:
        return None
    parts: list[str] = []
    if e.ctrl:
        parts.append("Ctrl")
    if e.alt:
        parts.append("Alt")
    # Shift+letter often already uppercased; keep Shift only with Ctrl/Alt or special keys.
    if e.shift and key.lower() not in {"shift"} and (e.ctrl or e.alt or len(key) > 1):
        parts.append("Shift")
    if e.meta:
        parts.append("Meta")
    # Normalize single-character keys to upper for letter shortcuts.
    key_label = key.upper() if len(key) == 1 else key
    # Flet may report "Delete" / "Enter" / "F2".
    parts.append(key_label)
    return "+".join(parts)


def bind_page_shortcuts(
    page: ft.Page,
    *,
    registry: CommandRegistry,
    make_context: Callable[[], CommandContext],
    on_dispatched: Callable[[str], None] | None = None,
) -> None:
    """Install ``page.on_keyboard_event`` once (replace, never nest)."""

    def on_key(e: ft.KeyboardEvent) -> None:
        sc = shortcut_string(e)
        if sc is None:
            return
        ctx = make_context()
        if registry.dispatch_shortcut(sc, ctx) and on_dispatched is not None:
            on_dispatched(sc)

    page.on_keyboard_event = on_key
    # Marker for tests / callers — binding is idempotent replace, not a chain.
    if page.data is None:
        page.data = {}
    if isinstance(page.data, dict):
        page.data[_BOUND_FLAG] = True
