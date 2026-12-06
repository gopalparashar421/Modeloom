"""Shared page chrome helpers for Plan 006 list/card surfaces."""

from __future__ import annotations

import flet as ft
import flet_shadcn_ui as shad

from modeloom.presentation.theme import Tokens


def page_scaffold(
    title: str,
    *,
    subtitle: str | None = None,
    toolbar: list[ft.Control] | None = None,
    body: ft.Control,
) -> ft.Control:
    header_row: list[ft.Control] = [
        ft.Column(
            spacing=2,
            tight=True,
            expand=True,
            controls=[
                ft.Text(title, size=22, weight=ft.FontWeight.W_600, color=Tokens.text),
                *([ft.Text(subtitle, size=13, color=Tokens.text_muted)] if subtitle else []),
            ],
        )
    ]
    if toolbar:
        header_row.append(ft.Row(spacing=Tokens.space_sm, tight=True, controls=toolbar))
    return ft.Container(
        expand=True,
        padding=Tokens.space_lg,
        bgcolor=Tokens.bg,
        content=ft.Column(
            expand=True,
            spacing=Tokens.space_md,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=header_row,
                ),
                ft.Container(expand=True, content=body),
            ],
        ),
    )


def list_card(
    *,
    title: str,
    subtitle: str,
    trailing: str | None = None,
    on_click=None,
) -> ft.Control:
    parts: list[ft.Control] = [
        ft.Column(
            spacing=2,
            expand=True,
            tight=True,
            controls=[
                ft.Text(title, size=15, weight=ft.FontWeight.W_600, color=Tokens.text),
                ft.Text(subtitle, size=12, color=Tokens.text_muted),
            ],
        )
    ]
    if trailing:
        parts.append(ft.Text(trailing, size=12, color=Tokens.accent))
    inner = ft.Container(
        padding=Tokens.space_md,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=parts,
        ),
    )
    card = shad.Card(content=inner)
    if on_click is not None:
        return ft.GestureDetector(content=card, on_tap=on_click)
    return card


def list_card_with_row_menu(
    *,
    title: str,
    subtitle: str,
    row_id: str,
    handlers: dict,
    trailing: str | None = None,
    on_click=None,
    registry=None,
) -> ft.Control:
    """list_card wrapped in a ROW ContextMenu."""
    from modeloom.application.commands import build_default_registry
    from modeloom.presentation.menus.wrap import wrap_row_menu

    card = list_card(title=title, subtitle=subtitle, trailing=trailing, on_click=on_click)
    reg = registry if registry is not None else build_default_registry()
    return wrap_row_menu(card, registry=reg, row_id=row_id, handlers=handlers)
