"""Studio session state — graph edits, selection, levels, undo (no Flet)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from modeloom.application.node_placement import next_node_position
from modeloom.domain.catalog import NODE_CATALOG, NodeTypeDef
from modeloom.domain.graph import (
    GraphDocument,
    GraphEdge,
    GraphNode,
    GraphValidationError,
    connect,
)


class StudioSessionError(Exception):
    """Invalid Studio session operation (wiring, depth, missing target)."""


@dataclass
class ViewportState:
    scale: float = 1.0
    offset_x: float = 0.0
    offset_y: float = 0.0


@dataclass
class StudioSession:
    """Mutable Studio editing session over a root GraphDocument."""

    project_id: str
    graph: GraphDocument
    selected_node_id: str | None = None
    selected_edge_id: str | None = None
    dirty: bool = False
    # Path of subgraph document ids from root; empty = root level.
    _level_path: list[str] = field(default_factory=list)
    _viewports: dict[str, ViewportState] = field(default_factory=dict)
    _undo: list[dict] = field(default_factory=list)
    _redo: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        if "" not in self._viewports:
            self._viewports[""] = ViewportState()

    # --- navigation / selection -------------------------------------------------

    def _subgraph(self, sg_id: str) -> GraphDocument:
        if sg_id in self.graph.subgraphs:
            return self.graph.subgraphs[sg_id]
        raise StudioSessionError(f"unknown subgraph {sg_id}")

    @property
    def current_graph(self) -> GraphDocument:
        if not self._level_path:
            return self.graph
        return self._subgraph(self._level_path[-1])

    @property
    def breadcrumb(self) -> list[str]:
        names = [self.graph.name]
        for sg_id in self._level_path:
            names.append(self._subgraph(sg_id).name)
        return names

    @property
    def viewport(self) -> ViewportState:
        key = self._viewport_key()
        if key not in self._viewports:
            self._viewports[key] = ViewportState()
        return self._viewports[key]

    def _viewport_key(self) -> str:
        return "/".join(self._level_path)

    def set_viewport(
        self,
        *,
        scale: float | None = None,
        offset_x: float | None = None,
        offset_y: float | None = None,
    ) -> None:
        vp = self.viewport
        if scale is not None:
            vp.scale = scale
        if offset_x is not None:
            vp.offset_x = offset_x
        if offset_y is not None:
            vp.offset_y = offset_y

    def select_node(self, node_id: str | None) -> None:
        self.selected_node_id = node_id
        if node_id is not None:
            self.selected_edge_id = None

    def select_edge(self, edge_id: str | None) -> None:
        self.selected_edge_id = edge_id
        if edge_id is not None:
            self.selected_node_id = None

    def navigation_depth(self) -> int:
        return len(self._level_path)

    def expand_node(self, node_id: str) -> None:
        node = self._require_node(node_id)
        if not node.compound or not node.subgraph_id:
            raise StudioSessionError(f"node {node_id} is not expandable")
        # Root=0; two expansions → depth 2; a third is refused (ADR-004).
        if self.navigation_depth() >= 2:
            raise StudioSessionError("graph depth exceeds maximum of 2")
        sg_id = node.subgraph_id
        if sg_id not in self.graph.subgraphs:
            raise StudioSessionError(f"missing subgraph {sg_id}")
        _ = self.viewport
        self._level_path.append(sg_id)
        self.selected_node_id = None
        self.selected_edge_id = None
        _ = self.viewport  # ensure child key exists

    def collapse_to_parent(self) -> None:
        if not self._level_path:
            raise StudioSessionError("already at root level")
        self._level_path.pop()
        self.selected_node_id = None
        self.selected_edge_id = None

    # --- mutations (undoable) ---------------------------------------------------

    def move_node(self, node_id: str, x: float, y: float) -> None:
        self._push_undo()
        node = self._require_node(node_id)
        node.x = x
        node.y = y
        self.dirty = True

    def connect_ports(
        self,
        source_node: str,
        source_port: str,
        target_node: str,
        target_port: str,
    ) -> GraphEdge:
        self._push_undo()
        try:
            edge = connect(
                self.current_graph,
                source_node,
                source_port,
                target_node,
                target_port,
            )
        except GraphValidationError as exc:
            self._undo.pop()  # discard empty-effect snapshot
            raise StudioSessionError(str(exc)) from exc
        self.dirty = True
        return edge

    def delete_selection(self) -> None:
        if self.selected_edge_id is None and self.selected_node_id is None:
            raise StudioSessionError("nothing selected")
        self._push_undo()
        g = self.current_graph
        if self.selected_edge_id is not None:
            g.edges = [e for e in g.edges if e.id != self.selected_edge_id]
            self.selected_edge_id = None
        elif self.selected_node_id is not None:
            nid = self.selected_node_id
            if nid not in g.nodes:
                self._undo.pop()
                raise StudioSessionError(f"unknown node {nid}")
            del g.nodes[nid]
            g.edges = [e for e in g.edges if e.source_node != nid and e.target_node != nid]
            self.selected_node_id = None
        self.dirty = True

    def add_node_from_catalog(
        self,
        type_id: str,
        *,
        x: float | None = None,
        y: float | None = None,
        catalog: dict[str, NodeTypeDef] | None = None,
    ) -> GraphNode:
        defs = catalog if catalog is not None else NODE_CATALOG
        if type_id not in defs:
            raise StudioSessionError(f"unknown catalog type {type_id}")
        typedef = defs[type_id]
        if x is None or y is None:
            auto_x, auto_y = next_node_position(list(self.current_graph.nodes.values()))
            x = auto_x if x is None else x
            y = auto_y if y is None else y
        self._push_undo()
        node_id = f"{type_id}-{uuid.uuid4().hex[:8]}"
        node = self.current_graph.add_node(
            id=node_id,
            type_id=typedef.type_id,
            title=typedef.title,
            inputs=dict(typedef.inputs),
            outputs=dict(typedef.outputs),
            compound=typedef.compound,
            params={p.name: p.default for p in typedef.params},
        )
        node.x = x
        node.y = y
        self.dirty = True
        self.select_node(node_id)
        return node

    def set_param(
        self,
        node_id: str,
        name: str,
        value: object,
        *,
        record_undo: bool = True,
    ) -> None:
        node = self._require_node(node_id)
        if record_undo:
            self._push_undo()
        node.params[name] = value
        self.dirty = True

    def mark_saved(self) -> None:
        self.dirty = False

    @property
    def can_undo(self) -> bool:
        return bool(self._undo)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo)

    def undo(self) -> None:
        if not self._undo:
            raise StudioSessionError("nothing to undo")
        self._redo.append(self._snapshot())
        snap = self._undo.pop()
        self._restore(snap)

    def redo(self) -> None:
        if not self._redo:
            raise StudioSessionError("nothing to redo")
        self._undo.append(self._snapshot())
        snap = self._redo.pop()
        self._restore(snap)

    def duplicate_node(self, node_id: str) -> GraphNode:
        src = self._require_node(node_id)
        self._push_undo()
        new_id = f"{src.type_id}-{uuid.uuid4().hex[:8]}"
        subgraph_id: str | None = None
        if src.compound and src.subgraph_id:
            old_sg = self.graph.subgraphs.get(src.subgraph_id)
            if old_sg is not None:
                subgraph_id = f"sg-{new_id}"
                dumped = old_sg.model_dump(mode="json")
                dumped["id"] = subgraph_id
                self.graph.subgraphs[subgraph_id] = GraphDocument.model_validate(dumped)
        node = self.current_graph.add_node(
            id=new_id,
            type_id=src.type_id,
            title=f"{src.title} copy",
            inputs=dict(src.inputs),
            outputs=dict(src.outputs),
            compound=src.compound,
            subgraph_id=subgraph_id,
            params=dict(src.params),
        )
        node.x = (src.x or 0.0) + 40.0
        node.y = (src.y or 0.0) + 40.0
        self.dirty = True
        self.select_node(new_id)
        return node

    def rename_node(self, node_id: str, title: str) -> None:
        cleaned = title.strip()
        if not cleaned:
            raise StudioSessionError("title required")
        self._push_undo()
        self._require_node(node_id).title = cleaned
        self.dirty = True

    def delete_node(self, node_id: str) -> None:
        self.select_node(node_id)
        self.delete_selection()

    def delete_edge(self, edge_id: str) -> None:
        self.select_edge(edge_id)
        self.delete_selection()

    def disconnect_port(self, node_id: str, port_name: str) -> int:
        self._require_node(node_id)
        g = self.current_graph
        before = len(g.edges)
        remaining = [
            e
            for e in g.edges
            if not (
                (e.source_node == node_id and e.source_port == port_name)
                or (e.target_node == node_id and e.target_port == port_name)
            )
        ]
        removed = before - len(remaining)
        if removed == 0:
            raise StudioSessionError("no connections on port")
        self._push_undo()
        g.edges = remaining
        if self.selected_edge_id and not any(e.id == self.selected_edge_id for e in g.edges):
            self.selected_edge_id = None
        self.dirty = True
        return removed

    def toggle_node_enabled(self, node_id: str) -> bool:
        """Toggle UI-only ``params['_enabled']`` (default True). Returns new state."""
        node = self._require_node(node_id)
        self._push_undo()
        current = bool(node.params.get("_enabled", True))
        node.params["_enabled"] = not current
        self.dirty = True
        return not current

    # --- internals --------------------------------------------------------------

    def _require_node(self, node_id: str) -> GraphNode:
        g = self.current_graph
        if node_id not in g.nodes:
            raise StudioSessionError(f"unknown node {node_id}")
        return g.nodes[node_id]

    def _snapshot(self) -> dict:
        return {
            "graph": self.graph.model_dump(mode="json"),
            "level_path": list(self._level_path),
            "selected_node_id": self.selected_node_id,
            "selected_edge_id": self.selected_edge_id,
            "dirty": self.dirty,
            "viewports": {
                k: {"scale": v.scale, "offset_x": v.offset_x, "offset_y": v.offset_y}
                for k, v in self._viewports.items()
            },
        }

    def _restore(self, snap: dict) -> None:
        self.graph = GraphDocument.model_validate(snap["graph"])
        self._level_path = list(snap["level_path"])
        self.selected_node_id = snap["selected_node_id"]
        self.selected_edge_id = snap["selected_edge_id"]
        self.dirty = snap["dirty"]
        self._viewports = {k: ViewportState(**v) for k, v in snap["viewports"].items()}

    def _push_undo(self) -> None:
        self._undo.append(self._snapshot())
        self._redo.clear()
