"""Default v0.1 command catalog (Plan 008 / E7)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from modeloom.application.commands.registry import CommandContext, CommandRegistry
from modeloom.application.studio_session import StudioSession, StudioSessionError
from modeloom.domain.commands import CommandDef, CommandTarget


def _session(ctx: CommandContext) -> StudioSession:
    if ctx.session is None:
        raise StudioSessionError("no studio session")
    return ctx.session


def _node_id(ctx: CommandContext) -> str:
    nid = ctx.extras.get("node_id") or (ctx.session.selected_node_id if ctx.session else None)
    if not nid:
        raise StudioSessionError("no node selected")
    return str(nid)


def _edge_id(ctx: CommandContext) -> str:
    eid = ctx.extras.get("edge_id") or (ctx.session.selected_edge_id if ctx.session else None)
    if not eid:
        raise StudioSessionError("no edge selected")
    return str(eid)


def _call_hook(ctx: CommandContext, name: str, *args: Any) -> Any:
    hook = ctx.extras.get(name)
    if callable(hook):
        return hook(*args)
    return None


def build_default_registry() -> CommandRegistry:
    """Register all v0.1 commands. ``edge.insert_node`` is intentionally absent."""
    reg = CommandRegistry()

    def undo_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        if not ctx.session.can_undo:
            return False, "nothing to undo"
        return True, None

    def redo_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        if not ctx.session.can_redo:
            return False, "nothing to redo"
        return True, None

    def selection_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        if ctx.session.selected_node_id is None and ctx.session.selected_edge_id is None:
            return False, "nothing selected"
        return True, None

    def node_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        nid = ctx.extras.get("node_id") or ctx.session.selected_node_id
        if not nid:
            return False, "no node selected"
        if nid not in ctx.session.current_graph.nodes:
            return False, "unknown node"
        return True, None

    def expand_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        ok, reason = node_enabled(ctx)
        if not ok:
            return ok, reason
        assert ctx.session is not None
        nid = str(ctx.extras.get("node_id") or ctx.session.selected_node_id)
        node = ctx.session.current_graph.nodes[nid]
        if not node.compound or not node.subgraph_id:
            return False, "not expandable"
        if ctx.session.navigation_depth() >= 2:
            return False, "max depth reached"
        return True, None

    def edge_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        eid = ctx.extras.get("edge_id") or ctx.session.selected_edge_id
        if not eid:
            return False, "no edge selected"
        if not any(e.id == eid for e in ctx.session.current_graph.edges):
            return False, "unknown edge"
        return True, None

    def port_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        nid = ctx.extras.get("node_id")
        port = ctx.extras.get("port_name")
        if not nid or not port:
            return False, "no port targeted"
        node = ctx.session.current_graph.nodes.get(str(nid))
        if node is None:
            return False, "unknown node"
        if port not in node.inputs and port not in node.outputs:
            return False, "unknown port"
        has = any(
            (e.source_node == nid and e.source_port == port)
            or (e.target_node == nid and e.target_port == port)
            for e in ctx.session.current_graph.edges
        )
        if not has:
            return False, "no connections"
        return True, None

    def row_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if not ctx.extras.get("row_id"):
            return False, "no row targeted"
        return True, None

    def session_ok(ctx: CommandContext) -> tuple[bool, str | None]:
        if ctx.session is None:
            return False, "no session"
        return True, None

    def run_cancel_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        if not callable(ctx.extras.get("on_cancel_run")):
            return False, "run cancel not wired"
        state = ctx.extras.get("run_state") or {}
        if state.get("lifecycle") != "running":
            return False, "no run in progress"
        return True, None

    def run_pipeline_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        ok, reason = session_ok(ctx)
        if not ok:
            return ok, reason
        if not callable(ctx.extras.get("on_run_pipeline")):
            return False, "run not wired"
        return True, None

    def view_python_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        ok, reason = session_ok(ctx)
        if not ok:
            return ok, reason
        if not callable(ctx.extras.get("on_view_python")):
            return False, "view python not wired"
        return True, None

    def run_from_here_enabled(ctx: CommandContext) -> tuple[bool, str | None]:
        ok, reason = node_enabled(ctx)
        if not ok:
            return ok, reason
        if not callable(ctx.extras.get("on_run_from_here")):
            return False, "run from here not wired"
        return True, None

    # --- edit / canvas ---------------------------------------------------------
    reg.register(
        CommandDef(
            id="edit.undo",
            label="Undo",
            shortcut="Ctrl+Z",
            target_kinds=[CommandTarget.CANVAS, CommandTarget.GLOBAL],
        ),
        execute=lambda ctx: _session(ctx).undo(),
        enabled=undo_enabled,
    )
    reg.register(
        CommandDef(
            id="edit.redo",
            label="Redo",
            shortcut="Ctrl+Y",
            target_kinds=[CommandTarget.CANVAS, CommandTarget.GLOBAL],
        ),
        execute=lambda ctx: _session(ctx).redo(),
        enabled=redo_enabled,
    )
    reg.register(
        CommandDef(
            id="edit.delete",
            label="Delete",
            shortcut="Delete",
            target_kinds=[CommandTarget.CANVAS, CommandTarget.GLOBAL],
        ),
        execute=lambda ctx: _session(ctx).delete_selection(),
        enabled=selection_enabled,
    )
    reg.register(
        CommandDef(
            id="canvas.zoom_fit",
            label="Zoom fit",
            shortcut="Ctrl+0",
            target_kinds=[CommandTarget.CANVAS, CommandTarget.GLOBAL],
        ),
        execute=lambda ctx: _session(ctx).set_viewport(scale=1.0, offset_x=0.0, offset_y=0.0),
        enabled=session_ok,
    )
    reg.register(
        CommandDef(
            id="canvas.add_node",
            label="Add node",
            shortcut="Ctrl+Shift+A",
            target_kinds=[CommandTarget.CANVAS],
        ),
        execute=lambda ctx: _session(ctx).add_node_from_catalog(
            str(ctx.extras.get("type_id") or "placeholder")
        ),
        enabled=session_ok,
    )

    # --- node ------------------------------------------------------------------
    reg.register(
        CommandDef(
            id="node.expand",
            label="Expand",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda ctx: _session(ctx).expand_node(_node_id(ctx)),
        enabled=expand_enabled,
    )
    reg.register(
        CommandDef(
            id="node.duplicate",
            label="Duplicate",
            shortcut="Ctrl+D",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda ctx: _session(ctx).duplicate_node(_node_id(ctx)),
        enabled=node_enabled,
    )
    reg.register(
        CommandDef(
            id="node.rename",
            label="Rename",
            shortcut="F2",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=_exec_rename,
        enabled=node_enabled,
    )
    reg.register(
        CommandDef(
            id="node.view_python",
            label="View Python",
            target_kinds=[CommandTarget.NODE, CommandTarget.CANVAS],
        ),
        execute=lambda ctx: _call_hook(ctx, "on_view_python"),
        enabled=view_python_enabled,
    )
    reg.register(
        CommandDef(
            id="node.run_from_here",
            label="Run from here",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda ctx: _call_hook(ctx, "on_run_from_here", _node_id(ctx)),
        enabled=run_from_here_enabled,
    )
    reg.register(
        CommandDef(
            id="node.toggle_enabled",
            label="Enable / disable",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda ctx: _session(ctx).toggle_node_enabled(_node_id(ctx)),
        enabled=node_enabled,
    )
    reg.register(
        CommandDef(
            id="node.delete",
            label="Delete",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda ctx: _session(ctx).delete_node(_node_id(ctx)),
        enabled=node_enabled,
    )

    # --- edge / port -----------------------------------------------------------
    reg.register(
        CommandDef(
            id="edge.delete",
            label="Delete edge",
            target_kinds=[CommandTarget.EDGE],
        ),
        execute=lambda ctx: _session(ctx).delete_edge(_edge_id(ctx)),
        enabled=edge_enabled,
    )
    reg.register(
        CommandDef(
            id="port.disconnect_all",
            label="Disconnect all",
            target_kinds=[CommandTarget.PORT],
        ),
        execute=lambda ctx: _session(ctx).disconnect_port(
            str(ctx.extras["node_id"]),
            str(ctx.extras["port_name"]),
        ),
        enabled=port_enabled,
    )

    # --- list rows -------------------------------------------------------------
    for cid, label in (
        ("row.open", "Open"),
        ("row.rename", "Rename"),
        ("row.duplicate", "Duplicate"),
        ("row.delete", "Delete"),
        ("row.copy_id", "Copy ID"),
    ):
        reg.register(
            CommandDef(id=cid, label=label, target_kinds=[CommandTarget.ROW]),
            execute=_make_row_exec(cid),
            enabled=row_enabled,
        )

    # --- run -------------------------------------------------------------------
    reg.register(
        CommandDef(
            id="run.pipeline",
            label="Run pipeline",
            shortcut="Ctrl+Enter",
            target_kinds=[CommandTarget.GLOBAL, CommandTarget.CANVAS],
        ),
        execute=lambda ctx: _call_hook(ctx, "on_run_pipeline"),
        enabled=run_pipeline_enabled,
    )
    reg.register(
        CommandDef(
            id="run.cancel",
            label="Cancel run",
            # No Escape shortcut — fights dialogs/sheets; use menu / toolbar Cancel.
            shortcut="Ctrl+Shift+C",
            target_kinds=[CommandTarget.GLOBAL, CommandTarget.CANVAS],
        ),
        execute=lambda ctx: _call_hook(ctx, "on_cancel_run"),
        enabled=run_cancel_enabled,
    )

    return reg


def _exec_rename(ctx: CommandContext) -> None:
    session = _session(ctx)
    nid = _node_id(ctx)
    title = ctx.extras.get("new_title")
    if title is None:
        prompted = _call_hook(ctx, "prompt_rename", nid)
        if prompted is None:
            raise StudioSessionError("rename requires new_title")
        title = prompted
    session.rename_node(nid, str(title))


def _make_row_exec(command_id: str) -> Callable[[CommandContext], None]:
    def _exec(ctx: CommandContext) -> None:
        handlers = ctx.extras.get("handlers") or {}
        key = command_id.removeprefix("row.")
        handler = handlers.get(key) or handlers.get(command_id)
        if not callable(handler):
            raise StudioSessionError(f"no handler for {command_id}")
        handler(ctx.extras.get("row_id"), ctx.extras)

    return _exec
