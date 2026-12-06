"""Top-level menu stubs — structure only; real commands are Plan 008."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuStubItem:
    label: str
    disabled: bool = True
    shortcut: str | None = None


@dataclass(frozen=True)
class MenuStub:
    label: str
    items: tuple[MenuStubItem, ...]


MENU_STUBS: tuple[MenuStub, ...] = (
    MenuStub(
        "File",
        (
            MenuStubItem("New project (soon)"),
            MenuStubItem("Open… (soon)"),
            MenuStubItem("Save (soon)"),
        ),
    ),
    MenuStub(
        "Edit",
        (
            # Live items come from CommandRegistry when shell passes registry=.
            MenuStubItem("Undo"),
            MenuStubItem("Redo"),
            MenuStubItem("Delete"),
        ),
    ),
    MenuStub(
        "View",
        (
            MenuStubItem("Zoom fit"),
            MenuStubItem("Toggle library (soon)"),
        ),
    ),
    MenuStub(
        "Run",
        (
            MenuStubItem("Run pipeline"),
            MenuStubItem("Cancel run"),
        ),
    ),
    MenuStub(
        "Help",
        (
            MenuStubItem("Documentation (soon)"),
            MenuStubItem("About Modeloom (soon)"),
        ),
    ),
)
