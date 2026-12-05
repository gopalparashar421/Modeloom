"""Build Flet controls from ParamSchema (no hard-coded per-node forms)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import flet as ft

from modeloom.application.param_forms import widget_kind_for
from modeloom.domain.catalog import ParamSchema
from modeloom.presentation.theme import Tokens

OnChange = Callable[[str, Any], None]


def build_param_field(param: ParamSchema, value: Any, *, on_change: OnChange) -> ft.Control:
    """One labeled field; help comes only from ``param.help`` (schema)."""
    kind = widget_kind_for(param)
    control = _value_control(kind, param, value, on_change=on_change)
    help_btn = ft.TextButton(
        content="?",
        tooltip=param.help,
        on_click=lambda _e, h=param.help, n=param.name: _noop(),
        style=ft.ButtonStyle(color=Tokens.accent),
    )
    # Expanded help affordance: muted text under the field (schema help only).
    return ft.Column(
        spacing=4,
        tight=True,
        controls=[
            ft.Row(
                spacing=4,
                controls=[
                    ft.Text(
                        param.name,
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=Tokens.text,
                        expand=True,
                    ),
                    help_btn,
                ],
            ),
            control,
            ft.Text(param.help, size=11, color=Tokens.text_muted),
            ft.Text(f"API: {param.api_mapping}", size=10, color=Tokens.text_muted),
        ],
    )


def _noop() -> None:
    return None


def _value_control(
    kind: str,
    param: ParamSchema,
    value: Any,
    *,
    on_change: OnChange,
) -> ft.Control:
    name = param.name
    if kind == "bool":
        return ft.Switch(
            label=name,
            value=bool(value) if value is not None else False,
            on_change=lambda e, n=name: on_change(n, bool(e.control.value)),
        )
    if kind == "enum":
        return ft.Dropdown(
            value=str(value) if value is not None else None,
            options=[ft.DropdownOption(key=c, text=c) for c in param.choices],
            dense=True,
            color=Tokens.text,
            border_color=Tokens.border,
            on_select=lambda e, n=name: on_change(n, e.control.value),
            enable_filter=True,
            enable_search=True,
        )
    if kind == "int":
        return ft.TextField(
            value="" if value is None else str(value),
            dense=True,
            color=Tokens.text,
            border_color=Tokens.border,
            hint_text="integer",
            tooltip=param.help,
            on_change=lambda e, n=name, p=param: on_change(n, _parse_int(e.control.value, p)),
        )
    if kind == "float":
        return ft.TextField(
            value="" if value is None else str(value),
            dense=True,
            color=Tokens.text,
            border_color=Tokens.border,
            hint_text="number",
            tooltip=param.help,
            on_change=lambda e, n=name: on_change(n, _parse_float(e.control.value)),
        )
    if kind == "path":
        path_field = ft.TextField(
            value="" if value is None else str(value),
            dense=True,
            expand=True,
            color=Tokens.text,
            border_color=Tokens.border,
            hint_text="path",
            tooltip=param.help,
            on_change=lambda e, n=name: on_change(n, e.control.value),
        )
        # Path picker affordance — FilePicker wiring is host-page owned; button is visible MVP.
        return ft.Row(
            spacing=4,
            controls=[
                path_field,
                ft.TextButton(
                    content="Browse",
                    tooltip=param.help,
                    style=ft.ButtonStyle(color=Tokens.accent),
                ),
            ],
        )
    if kind == "code":
        return ft.TextField(
            value="" if value is None else str(value),
            multiline=True,
            min_lines=6,
            max_lines=16,
            color=Tokens.text,
            border_color=Tokens.border,
            tooltip=param.help,
            on_change=lambda e, n=name: on_change(n, e.control.value),
        )
    # string
    return ft.TextField(
        value="" if value is None else str(value),
        dense=True,
        color=Tokens.text,
        border_color=Tokens.border,
        tooltip=param.help,
        on_change=lambda e, n=name: on_change(n, e.control.value),
    )


def _parse_int(raw: str, param: ParamSchema) -> int | None:
    text = (raw or "").strip()
    if text == "":
        return None
    try:
        return int(text)
    except ValueError:
        return param.default if isinstance(param.default, int) else None


def _parse_float(raw: str) -> float | None:
    text = (raw or "").strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None
