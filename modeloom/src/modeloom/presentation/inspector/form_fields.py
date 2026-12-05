"""Build shadcn form controls from ParamSchema (no hard-coded per-node forms)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import flet as ft
import flet_shadcn_ui as shad

from modeloom.application.param_forms import widget_kind_for
from modeloom.domain.catalog import ParamSchema
from modeloom.presentation.theme import Tokens

OnChange = Callable[[str, Any], None]


def build_param_field(param: ParamSchema, value: Any, *, on_change: OnChange) -> ft.Control:
    """One labeled field; help comes only from ``param.help`` (schema)."""
    kind = widget_kind_for(param)
    control = _value_control(kind, param, value, on_change=on_change)
    return ft.Column(
        spacing=4,
        tight=True,
        controls=[
            control,
            ft.Text(f"API: {param.api_mapping}", size=10, color=Tokens.text_muted),
        ],
    )


def _value_control(
    kind: str,
    param: ParamSchema,
    value: Any,
    *,
    on_change: OnChange,
) -> ft.Control:
    name = param.name
    help_text = param.help
    if kind == "bool":
        return shad.Switch(
            label=name,
            sublabel=help_text,
            value=bool(value) if value is not None else False,
            on_change=lambda e, n=name: on_change(n, bool(e.control.value)),
        )
    if kind == "enum":
        return shad.Select(
            label=name,
            description=help_text,
            value=str(value) if value is not None else None,
            placeholder="Choose…",
            options=[shad.SelectOption(value=c, text=c) for c in param.choices],
            on_change=lambda e, n=name: on_change(n, e.control.value),
        )
    if kind == "int":
        return shad.Input(
            label=name,
            description=help_text,
            value="" if value is None else str(value),
            placeholder="integer",
            on_change=lambda e, n=name, p=param: on_change(n, _parse_int(e.control.value, p)),
        )
    if kind == "float":
        return shad.Input(
            label=name,
            description=help_text,
            value="" if value is None else str(value),
            placeholder="number",
            on_change=lambda e, n=name: on_change(n, _parse_float(e.control.value)),
        )
    if kind == "path":
        return ft.Row(
            spacing=4,
            controls=[
                ft.Container(
                    expand=True,
                    content=shad.Input(
                        label=name,
                        description=help_text,
                        value="" if value is None else str(value),
                        placeholder="path",
                        on_change=lambda e, n=name: on_change(n, e.control.value),
                    ),
                ),
                shad.Button(
                    content="Browse",
                    variant=shad.ButtonVariant.OUTLINE,
                    size=shad.ButtonSize.SM,
                ),
            ],
        )
    if kind == "code":
        return shad.Textarea(
            label=name,
            description=help_text,
            value="" if value is None else str(value),
            min_height=140,
            on_change=lambda e, n=name: on_change(n, e.control.value),
        )
    return shad.Input(
        label=name,
        description=help_text,
        value="" if value is None else str(value),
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
