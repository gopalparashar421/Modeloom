"""Dark design tokens — no hard-coded colors outside this module."""

from __future__ import annotations

import flet as ft


class Tokens:
    bg = ft.Colors.BLACK
    surface = ft.Colors.GREY_900
    surface_elevated = ft.Colors.GREY_800
    border = ft.Colors.GREY_700
    text = ft.Colors.WHITE
    text_muted = ft.Colors.GREY_400
    accent = ft.Colors.CYAN_400
    danger = ft.Colors.RED_400
    ok = ft.Colors.LIGHT_GREEN_400
    warn = ft.Colors.AMBER_400
    nav_width = 220
    space_sm = 8
    space_md = 16
    space_lg = 24
    # Node palette (Studio will consume later)
    node_ml = ft.Colors.BLUE_400
    node_dl = ft.Colors.PURPLE_400
    node_rl = ft.Colors.TEAL_400
    node_data = ft.Colors.ORANGE_400
