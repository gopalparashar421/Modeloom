"""App-wide flet-shadcn-ui Theme host (Plan 011 Phase B)."""

from __future__ import annotations

import flet as ft
import flet_shadcn_ui as shad
from flet.controls.types import Brightness


def wrap_app_chrome(content: ft.Control, *, expand: bool = False) -> shad.Theme:
    """Wrap chrome (not the canvas) in dark SLATE Theme (ADR-001).

    ``expand`` defaults to False — a Theme with expand=True as a Column child
    steals vertical space (empty half-page above Studio). Pass expand=True only
    for row siblings that must stretch.

    Do **not** place Composition A (InteractiveViewer/Stack/canvas) under this
    Theme — ShadTheme breaks positioned Stack layout (edges bleed).
    """
    return shad.Theme(
        content=content,
        color_scheme=shad.ColorScheme.SLATE,
        brightness=Brightness.DARK,
        expand=expand,
    )
