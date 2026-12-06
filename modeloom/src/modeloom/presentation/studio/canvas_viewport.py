"""CanvasViewport — Composition A (InteractiveViewer + Stack + flet.canvas edges)."""

from __future__ import annotations

import contextlib
from collections.abc import Callable

import flet as ft
import flet.canvas as cv

from modeloom.application.studio_session import StudioSession
from modeloom.domain.graph import GraphDocument, GraphNode
from modeloom.presentation.studio.edges import (
    NODE_H,
    NODE_W,
    PORT_R,
    WORLD_H,
    WORLD_W,
    cubic_edge_points,
    port_anchors,
)
from modeloom.presentation.theme import Tokens


class CanvasViewport:
    """Presentation encapsulation of ADR-005 Composition A for Studio."""

    def __init__(
        self,
        session: StudioSession,
        *,
        on_changed: Callable[[], None] | None = None,
        node_statuses: dict[str, str] | None = None,
    ) -> None:
        self._session = session
        self._on_changed = on_changed
        self._node_statuses: dict[str, str] = node_statuses if node_statuses is not None else {}
        self._node_controls: dict[str, ft.GestureDetector] = {}
        self._edge_canvas = cv.Canvas(width=WORLD_W, height=WORLD_H, shapes=[])
        # Match spike Composition A: sized world Stack + InteractiveViewer(expand).
        # Studio page isolates this behind a Stack with left/right insets so the
        # world intrinsic size cannot clip the library/inspector.
        self._world = ft.Stack(width=WORLD_W, height=WORLD_H, controls=[])
        self._viewer = ft.InteractiveViewer(
            expand=True,
            min_scale=0.5,
            max_scale=2.0,
            boundary_margin=ft.Margin.all(300),
            constrained=False,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            interaction_update_interval=50,
            content=self._world,
        )
        self._wire_draft: tuple[str, str] | None = None  # (node_id, port_name)
        self._drag_origin: dict[str, tuple[float, float]] = {}
        self._status = ft.Text("", size=11, color=Tokens.text_muted)
        self.root = ft.Container(
            expand=True,
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            bgcolor=Tokens.surface,
            content=self._viewer,
        )
        self.rebuild()

    @property
    def status_text(self) -> ft.Text:
        return self._status

    def rebuild(self) -> None:
        graph = self._session.current_graph
        self._node_controls.clear()
        controls: list[ft.Control] = [
            ft.Container(width=WORLD_W, height=WORLD_H, bgcolor=Tokens.surface),
            self._edge_canvas,
        ]
        for node in graph.nodes.values():
            gd = self._build_node_control(node)
            self._node_controls[node.id] = gd
            controls.append(gd)
        self._world.controls = controls
        self._refresh_edges(graph)
        with contextlib.suppress(RuntimeError):
            self._world.update()

    def _notify(self) -> None:
        if self._on_changed is not None:
            self._on_changed()

    def set_status(self, msg: str) -> None:
        self._status.value = msg
        with contextlib.suppress(RuntimeError):
            self._status.update()

    def set_node_statuses(self, statuses: dict[str, str]) -> None:
        self._node_statuses = dict(statuses)
        self.rebuild()

    def _set_status(self, msg: str) -> None:
        self.set_status(msg)

    def _build_node_control(self, node: GraphNode) -> ft.GestureDetector:
        selected = self._session.selected_node_id == node.id
        border = Tokens.accent if selected else Tokens.border
        kind = "compound" if node.compound else "atomic"
        badge = self._node_statuses.get(node.id)
        subtitle = f"{kind} · {badge}" if badge else kind
        expand_btn: ft.Control | None = None
        if node.compound:
            expand_btn = ft.TextButton(
                content="Open",
                on_click=lambda _e, nid=node.id: self._on_expand(nid),
                style=ft.ButtonStyle(color=Tokens.accent),
            )

        out_ports = [
            ft.GestureDetector(
                content=ft.Container(
                    width=PORT_R * 2,
                    height=PORT_R * 2,
                    bgcolor=Tokens.warn,
                    border_radius=PORT_R,
                    tooltip=f"out:{name} ({ptype.value})",
                ),
                on_tap=lambda _e, nid=node.id, pname=name: self._on_port_out(nid, pname),
                mouse_cursor=ft.MouseCursor.CLICK,
            )
            for name, ptype in node.outputs.items()
        ]
        in_ports = [
            ft.GestureDetector(
                content=ft.Container(
                    width=PORT_R * 2,
                    height=PORT_R * 2,
                    bgcolor=Tokens.warn,
                    border_radius=PORT_R,
                    tooltip=f"in:{name} ({ptype.value})",
                ),
                on_tap=lambda _e, nid=node.id, pname=name: self._on_port_in(nid, pname),
                mouse_cursor=ft.MouseCursor.CLICK,
            )
            for name, ptype in node.inputs.items()
        ]

        body = ft.Container(
            width=NODE_W,
            height=NODE_H,
            bgcolor=Tokens.surface_elevated,
            border=ft.Border.all(2, border),
            border_radius=8,
            padding=ft.Padding.symmetric(horizontal=8, vertical=6),
            content=ft.Column(
                spacing=2,
                tight=True,
                controls=[
                    ft.Row(
                        spacing=4,
                        controls=[
                            ft.Text(
                                node.title,
                                size=13,
                                weight=ft.FontWeight.W_600,
                                color=Tokens.text,
                                expand=True,
                            ),
                            *([expand_btn] if expand_btn else []),
                        ],
                    ),
                    ft.Text(subtitle, size=10, color=Tokens.text_muted),
                    ft.Row(
                        spacing=4,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(spacing=2, controls=in_ports),
                            ft.Row(spacing=2, controls=out_ports),
                        ],
                    ),
                ],
            ),
        )

        return ft.GestureDetector(
            content=body,
            left=node.x or 0.0,
            top=node.y or 0.0,
            drag_interval=0,
            on_tap=lambda _e, nid=node.id: self._on_select_node(nid),
            on_pan_start=lambda _e, nid=node.id: self._on_pan_start(nid),
            on_pan_update=lambda e, nid=node.id: self._on_pan_update(nid, e),
            on_pan_end=lambda _e, nid=node.id: self._on_pan_end(nid),
            mouse_cursor=ft.MouseCursor.MOVE,
        )

    def _on_select_node(self, node_id: str) -> None:
        self._session.select_node(node_id)
        self.rebuild()
        self._notify()

    def _on_expand(self, node_id: str) -> None:
        from modeloom.application.studio_session import StudioSessionError

        try:
            self._session.expand_node(node_id)
            self.rebuild()
            self._notify()
            self._set_status(f"Expanded {node_id}")
        except StudioSessionError as exc:
            self._set_status(str(exc))

    def _on_port_out(self, node_id: str, port: str) -> None:
        self._wire_draft = (node_id, port)
        self._set_status(f"Wiring from {node_id}.{port} — tap an input")

    def _on_port_in(self, node_id: str, port: str) -> None:
        from modeloom.application.studio_session import StudioSessionError

        if self._wire_draft is None:
            self._set_status("Select an output port first")
            return
        src_node, src_port = self._wire_draft
        self._wire_draft = None
        try:
            self._session.connect_ports(src_node, src_port, node_id, port)
            self.rebuild()
            self._notify()
            self._set_status(f"Connected {src_node}.{src_port} → {node_id}.{port}")
        except StudioSessionError as exc:
            self._set_status(f"Refused: {exc}")

    def _on_pan_start(self, node_id: str) -> None:
        node = self._session.current_graph.nodes[node_id]
        self._drag_origin[node_id] = (node.x or 0.0, node.y or 0.0)
        self._viewer.pan_enabled = False
        with contextlib.suppress(RuntimeError):
            self._viewer.update()

    def _on_pan_update(self, node_id: str, e: ft.Event[ft.GestureDetector]) -> None:
        if e.local_delta is None:
            return
        node = self._session.current_graph.nodes[node_id]
        x = (node.x or 0.0) + e.local_delta.x
        y = (node.y or 0.0) + e.local_delta.y
        node.x = x
        node.y = y
        gd = self._node_controls[node_id]
        gd.left = x
        gd.top = y
        with contextlib.suppress(RuntimeError):
            gd.update()
        self._refresh_edges(self._session.current_graph)

    def _on_pan_end(self, node_id: str) -> None:
        self._viewer.pan_enabled = True
        with contextlib.suppress(RuntimeError):
            self._viewer.update()
        node = self._session.current_graph.nodes[node_id]
        final = (node.x or 0.0, node.y or 0.0)
        origin = self._drag_origin.pop(node_id, None)
        if origin is not None:
            node.x, node.y = origin
            self._session.move_node(node_id, final[0], final[1])
        self._notify()

    def _refresh_edges(self, graph: GraphDocument) -> None:
        shapes: list[cv.Shape] = []
        for edge in graph.edges:
            src = graph.nodes.get(edge.source_node)
            tgt = graph.nodes.get(edge.target_node)
            if src is None or tgt is None:
                continue
            (x0, y0), _ = port_anchors(x=src.x or 0.0, y=src.y or 0.0)
            _, (x1, y1) = port_anchors(x=tgt.x or 0.0, y=tgt.y or 0.0)
            p0, c1, c2, p3 = cubic_edge_points(x0, y0, x1, y1)
            selected = self._session.selected_edge_id == edge.id
            color = Tokens.accent if selected else Tokens.node_data
            shapes.append(
                cv.Path(
                    elements=[
                        cv.Path.MoveTo(p0[0], p0[1]),
                        cv.Path.CubicTo(c1[0], c1[1], c2[0], c2[1], p3[0], p3[1]),
                    ],
                    paint=ft.Paint(
                        color=color,
                        stroke_width=2.5 if selected else 2,
                        style=ft.PaintingStyle.STROKE,
                        stroke_cap=ft.StrokeCap.ROUND,
                    ),
                )
            )
            for px, py in ((x0, y0), (x1, y1)):
                shapes.append(
                    cv.Circle(
                        px,
                        py,
                        PORT_R,
                        paint=ft.Paint(
                            color=Tokens.warn,
                            style=ft.PaintingStyle.FILL,
                        ),
                    )
                )
        self._edge_canvas.shapes = shapes
        with contextlib.suppress(RuntimeError):
            self._edge_canvas.update()
