"""Menu label formatting for command entries (Plan 008)."""

from __future__ import annotations

from modeloom.application.commands.registry import MenuEntry


def menu_item_label(entry: MenuEntry) -> str:
    """Disabled presentation: ``Label (reason)``; otherwise plain label."""
    if entry.enabled or not entry.reason:
        return entry.label
    return f"{entry.label} ({entry.reason})"
