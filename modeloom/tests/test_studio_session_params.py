"""Session param edits round-trip into graph JSON (Plan 004)."""

from __future__ import annotations

from modeloom.application.studio_session import StudioSession
from modeloom.domain.template_skeletons import build_sklearn_skeleton


def test_set_param_marks_dirty_and_undoable() -> None:
    session = StudioSession(project_id="p", graph=build_sklearn_skeleton())
    session.set_param("train", "n_estimators", 250)
    assert session.current_graph.nodes["train"].params["n_estimators"] == 250
    assert session.dirty is True
    session.undo()
    assert session.current_graph.nodes["train"].params["n_estimators"] == 100


def test_custom_python_code_round_trips() -> None:
    session = StudioSession(project_id="p", graph=build_sklearn_skeleton())
    node = session.add_node_from_catalog("custom_python", x=10, y=10)
    session.set_param(node.id, "code", "print('hi')\n")
    assert session.current_graph.nodes[node.id].params["code"] == "print('hi')\n"
