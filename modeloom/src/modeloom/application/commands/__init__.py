"""Application command registry (Plan 008 / ADR-009)."""

from modeloom.application.commands.catalog import build_default_registry
from modeloom.application.commands.host import CommandHost
from modeloom.application.commands.labels import menu_item_label
from modeloom.application.commands.registry import (
    CommandContext,
    CommandRegistry,
    MenuEntry,
    RegisteredCommand,
    normalize_shortcut,
)

__all__ = [
    "CommandContext",
    "CommandHost",
    "CommandRegistry",
    "MenuEntry",
    "RegisteredCommand",
    "build_default_registry",
    "menu_item_label",
    "normalize_shortcut",
]
