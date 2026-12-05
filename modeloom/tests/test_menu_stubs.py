"""Top-level menu stubs (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.presentation.menu_stubs import MENU_STUBS


def test_menu_stubs_file_edit_view_run_help() -> None:
    assert [m.label for m in MENU_STUBS] == ["File", "Edit", "View", "Run", "Help"]


def test_menu_stub_items_are_disabled_placeholders() -> None:
    for menu in MENU_STUBS:
        assert menu.items, f"{menu.label} needs at least one stub item"
        for item in menu.items:
            assert item.disabled is True
            assert "soon" in item.label.lower() or item.label
            # No shortcut strings claimed for Plan 008 ownership
            assert item.shortcut is None
