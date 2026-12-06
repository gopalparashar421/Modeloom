"""Plan 008 — command registry core (TDD)."""

from __future__ import annotations

from modeloom.application.studio_session import StudioSession
from modeloom.domain.commands import CommandDef, CommandTarget
from modeloom.domain.templates.registry import load_template_graph


def test_registry_registers_and_looks_up() -> None:
    from modeloom.application.commands import CommandContext, CommandRegistry

    reg = CommandRegistry()
    called: list[str] = []

    def run(_ctx: CommandContext) -> None:
        called.append("ok")

    reg.register(
        CommandDef(
            id="edit.undo",
            label="Undo",
            shortcut="Ctrl+Z",
            target_kinds=[CommandTarget.CANVAS, CommandTarget.GLOBAL],
        ),
        execute=run,
        enabled=lambda _ctx: (True, None),
    )
    cmd = reg.get("edit.undo")
    assert cmd.definition.label == "Undo"
    assert cmd.definition.shortcut == "Ctrl+Z"
    ctx = CommandContext(target=CommandTarget.GLOBAL)
    assert cmd.enabled(ctx) == (True, None)
    cmd.execute(ctx)
    assert called == ["ok"]


def test_menu_items_for_target_filter_and_disable_suffix() -> None:
    from modeloom.application.commands import CommandContext, CommandRegistry
    from modeloom.application.commands.labels import menu_item_label

    reg = CommandRegistry()
    reg.register(
        CommandDef(
            id="edit.undo",
            label="Undo",
            shortcut="Ctrl+Z",
            target_kinds=[CommandTarget.CANVAS],
        ),
        execute=lambda _c: None,
        enabled=lambda _c: (False, "nothing to undo"),
    )
    reg.register(
        CommandDef(
            id="edit.redo",
            label="Redo",
            shortcut="Ctrl+Y",
            target_kinds=[CommandTarget.CANVAS],
        ),
        execute=lambda _c: None,
        enabled=lambda _c: (True, None),
    )
    reg.register(
        CommandDef(
            id="node.delete",
            label="Delete",
            target_kinds=[CommandTarget.NODE],
        ),
        execute=lambda _c: None,
        enabled=lambda _c: (True, None),
    )
    ctx = CommandContext(target=CommandTarget.CANVAS)
    items = reg.menu_entries(ctx)
    assert [i.command_id for i in items] == ["edit.undo", "edit.redo"]
    undo = items[0]
    assert undo.enabled is False
    assert menu_item_label(undo) == "Undo (nothing to undo)"
    assert items[1].enabled is True
    assert menu_item_label(items[1]) == "Redo"


def test_v0_1_catalog_has_required_ids_no_insert_on_edge() -> None:
    from modeloom.application.commands import build_default_registry

    reg = build_default_registry()
    required = {
        "edit.undo",
        "edit.redo",
        "edit.delete",
        "canvas.zoom_fit",
        "canvas.add_node",
        "node.expand",
        "node.duplicate",
        "node.rename",
        "node.view_python",
        "node.run_from_here",
        "node.toggle_enabled",
        "node.delete",
        "edge.delete",
        "port.disconnect_all",
        "row.open",
        "row.rename",
        "row.duplicate",
        "row.delete",
        "row.copy_id",
        "run.pipeline",
        "run.cancel",
    }
    ids = set(reg.ids())
    assert required <= ids
    assert "edge.insert_node" not in ids


def test_undo_enablement_uses_session() -> None:
    from modeloom.application.commands import CommandContext, build_default_registry

    reg = build_default_registry()
    session = StudioSession(
        project_id="p",
        graph=load_template_graph("tmpl-sklearn-iris"),
    )
    ctx = CommandContext(target=CommandTarget.CANVAS, session=session)
    enabled, reason = reg.get("edit.undo").enabled(ctx)
    assert enabled is False
    assert reason is not None
    session.add_node_from_catalog("placeholder")
    enabled2, _ = reg.get("edit.undo").enabled(ctx)
    assert enabled2 is True


def test_dispatch_shortcut() -> None:
    from modeloom.application.commands import CommandContext, build_default_registry

    reg = build_default_registry()
    session = StudioSession(
        project_id="p",
        graph=load_template_graph("tmpl-sklearn-iris"),
    )
    before = len(session.current_graph.nodes)
    session.add_node_from_catalog("placeholder")
    assert len(session.current_graph.nodes) == before + 1
    assert session.can_undo is True
    ctx = CommandContext(target=CommandTarget.GLOBAL, session=session)
    assert reg.dispatch_shortcut("Ctrl+Z", ctx) is True
    assert len(session.current_graph.nodes) == before
    assert session.can_undo is False


def test_duplicate_node_command() -> None:
    from modeloom.application.commands import CommandContext, build_default_registry

    reg = build_default_registry()
    session = StudioSession(
        project_id="p",
        graph=load_template_graph("tmpl-sklearn-iris"),
    )
    nid = next(iter(session.graph.nodes))
    before = len(session.current_graph.nodes)
    ctx = CommandContext(
        target=CommandTarget.NODE,
        session=session,
        extras={"node_id": nid},
    )
    reg.get("node.duplicate").execute(ctx)
    assert len(session.current_graph.nodes) == before + 1
