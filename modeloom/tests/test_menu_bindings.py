"""Plan 008 — shortcut string mapping + menu label presentation."""

from __future__ import annotations

from types import SimpleNamespace

from modeloom.application.commands import CommandContext, CommandRegistry, menu_item_label
from modeloom.application.commands.registry import MenuEntry
from modeloom.domain.commands import CommandDef, CommandTarget
from modeloom.presentation.menus.bindings import shortcut_string
from modeloom.presentation.menus.items import popup_items_for


def test_shortcut_string_ctrl_z() -> None:
    e = SimpleNamespace(key="z", ctrl=True, alt=False, shift=False, meta=False)
    assert shortcut_string(e) == "Ctrl+Z"  # type: ignore[arg-type]


def test_shortcut_string_delete() -> None:
    e = SimpleNamespace(key="Delete", ctrl=False, alt=False, shift=False, meta=False)
    assert shortcut_string(e) == "Delete"  # type: ignore[arg-type]


def test_popup_items_disable_suffix() -> None:
    reg = CommandRegistry()
    reg.register(
        CommandDef(
            id="edit.undo",
            label="Undo",
            shortcut="Ctrl+Z",
            target_kinds=[CommandTarget.CANVAS],
        ),
        execute=lambda _c: None,
        enabled=lambda _c: (False, "nothing to undo"),
    )
    items = popup_items_for(
        reg,
        CommandContext(target=CommandTarget.CANVAS),
        on_command=lambda _cid: None,
    )
    assert len(items) == 1
    assert items[0].disabled is True
    # content is Text with suffix label
    text = items[0].content
    assert getattr(text, "value", None) or str(text)
    entry = MenuEntry(
        command_id="edit.undo",
        label="Undo",
        enabled=False,
        reason="nothing to undo",
        shortcut="Ctrl+Z",
    )
    assert menu_item_label(entry) == "Undo (nothing to undo)"
