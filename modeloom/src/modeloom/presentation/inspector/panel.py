"""Inspector shell: header, schema form, View Python tab (Plan 004)."""

from __future__ import annotations

import contextlib
from collections.abc import Callable

import flet as ft
import flet_shadcn_ui as shad
from flet_code_editor import CodeEditor, CodeLanguage

from modeloom.application.code_preview import preview_python
from modeloom.application.param_forms import validate_node_params
from modeloom.application.studio_session import StudioSession
from modeloom.domain.catalog import NODE_CATALOG
from modeloom.presentation.inspector.form_fields import build_param_field
from modeloom.presentation.theme import Tokens


class InspectorPanel:
    """Right-rail inspector bound to ``session.selected_node_id``."""

    def __init__(
        self,
        session: StudioSession,
        *,
        on_changed: Callable[[], None] | None = None,
        on_expand: Callable[[str], None] | None = None,
        on_command: Callable[[str, str], None] | None = None,
    ) -> None:
        self._session = session
        self._on_changed = on_changed
        self._on_expand = on_expand
        # Preferred: dispatch via command registry (Plan 008). Falls back to on_expand.
        self._on_command = on_command
        self._header = ft.Column(spacing=4, tight=True)
        self._form_body = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
        self._footer = ft.Text("", size=12, color=Tokens.text_muted)
        self._notice = ft.Text("", size=12, color=Tokens.warn)
        self._code = CodeEditor(
            value="",
            read_only=True,
            language=CodeLanguage.PYTHON,
            expand=True,
            height=280,
        )
        self._editable_code = CodeEditor(
            value="",
            read_only=False,
            language=CodeLanguage.PYTHON,
            expand=True,
            height=220,
            on_change=self._on_custom_code_change,
        )
        self._tabs = ft.Tabs(
            selected_index=0,
            on_change=lambda _e: self.refresh(),
            expand=True,
            length=2,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Params"),
                            ft.Tab(label="View Python"),
                        ]
                    ),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(
                                expand=True,
                                padding=Tokens.space_sm,
                                content=ft.Column(
                                    expand=True,
                                    controls=[self._notice, self._form_body, self._footer],
                                ),
                            ),
                            ft.Container(
                                expand=True,
                                padding=Tokens.space_sm,
                                content=ft.Column(
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            "Read-only preview (v0.1) — hand-written snippet",
                                            size=11,
                                            color=Tokens.text_muted,
                                        ),
                                        self._code,
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )
        # No expand on root — parent Studio panel owns width; expand here made
        # the Row treat the inspector as a flex child and clipped it off-screen.
        self.root = ft.Container(
            bgcolor=Tokens.surface,
            padding=Tokens.space_sm,
            content=ft.Column(
                spacing=8,
                tight=True,
                controls=[
                    ft.Text("Inspector", size=14, weight=ft.FontWeight.W_600, color=Tokens.text),
                    self._header,
                    self._tabs,
                ],
            ),
        )
        self.refresh()

    def refresh(self) -> None:
        nid = self._session.selected_node_id
        if nid is None or nid not in self._session.current_graph.nodes:
            self._paint_empty()
            return
        node = self._session.current_graph.nodes[nid]
        typedef = NODE_CATALOG.get(node.type_id)
        if typedef is None:
            self._header.controls = [
                ft.Text(node.title, size=16, weight=ft.FontWeight.W_600, color=Tokens.text),
                ft.Text(f"Unknown type {node.type_id}", color=Tokens.danger, size=12),
            ]
            self._form_body.controls = []
            self._footer.value = "invalid — type missing from catalog"
            self._footer.color = Tokens.danger
            self._safe_update()
            return

        expand_controls: list[ft.Control] = []
        can_expand = node.compound and (self._on_command is not None or self._on_expand is not None)
        if can_expand:

            def _expand(_e: object, i: str = nid) -> None:
                if self._on_command is not None:
                    self._on_command("node.expand", i)
                elif self._on_expand is not None:
                    self._on_expand(i)

            expand_controls.append(
                shad.Button(
                    content="Expand",
                    variant=shad.ButtonVariant.SECONDARY,
                    size=shad.ButtonSize.SM,
                    on_click=_expand,
                )
            )
        self._header.controls = [
            ft.Text(node.title, size=16, weight=ft.FontWeight.W_600, color=Tokens.text),
            ft.Text(
                f"{typedef.category} · {typedef.type_id}",
                size=12,
                color=Tokens.text_muted,
            ),
            *expand_controls,
        ]

        if typedef.type_id == "custom_python":
            self._notice.value = "Custom Python is not executed in this version."
            code_val = str(node.params.get("code", ""))
            self._editable_code.value = code_val
            other_fields = [
                build_param_field(p, node.params.get(p.name, p.default), on_change=self._on_param)
                for p in typedef.params
                if p.name != "code"
            ]
            self._form_body.controls = [*other_fields, self._editable_code]
        else:
            self._notice.value = ""
            self._form_body.controls = [
                build_param_field(p, node.params.get(p.name, p.default), on_change=self._on_param)
                for p in typedef.params
            ]

        errors = validate_node_params(typedef, node.params)
        if errors:
            self._footer.value = "invalid — " + "; ".join(errors)
            self._footer.color = Tokens.danger
        else:
            self._footer.value = "valid"
            self._footer.color = Tokens.ok

        self._code.value = self._preview_text()
        self._safe_update()

    def _preview_text(self) -> str:
        level = self._session.breadcrumb[-1] if self._session.breadcrumb else "Pipeline"
        return preview_python(
            self._session.graph.id,
            level=level,
            at_root=self._session.navigation_depth() == 0,
        )

    def _paint_empty(self) -> None:
        self._header.controls = [
            ft.Text("No node selected", size=14, color=Tokens.text),
            ft.Text(
                "Click a node on the canvas to configure its parameters and peek at Python.",
                size=12,
                color=Tokens.text_muted,
            ),
        ]
        self._form_body.controls = []
        self._notice.value = ""
        self._footer.value = ""
        self._code.value = self._preview_text()
        self._safe_update()

    def _on_param(self, name: str, value: object) -> None:
        nid = self._session.selected_node_id
        if nid is None:
            return
        self._session.set_param(nid, name, value)
        self.refresh()
        if self._on_changed is not None:
            self._on_changed()

    def _on_custom_code_change(self, e: ft.ControlEvent) -> None:
        nid = self._session.selected_node_id
        if nid is None:
            return
        # Keystrokes skip undo snapshots (avoid one entry per character).
        self._session.set_param(nid, "code", e.control.value or "", record_undo=False)
        if self._on_changed is not None:
            self._on_changed()

    def _safe_update(self) -> None:
        with contextlib.suppress(RuntimeError):
            self._header.update()
            self._form_body.update()
            self._footer.update()
            self._notice.update()
            self._code.update()
            self._editable_code.update()
            self.root.update()
