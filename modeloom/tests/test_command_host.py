"""Shared CommandHost consolidates the app registry (Plan 008 review)."""

from __future__ import annotations

from modeloom.application.commands import CommandHost
from modeloom.application.studio_session import StudioSession
from modeloom.domain.commands import CommandTarget
from modeloom.domain.templates.registry import load_template_graph


def test_command_host_single_registry_and_ui_callback() -> None:
    host = CommandHost()
    session = StudioSession(
        project_id="p",
        graph=load_template_graph("tmpl-sklearn-iris"),
    )
    host.set_session(session)
    refreshed: list[str] = []
    host.set_ui_callback(lambda: refreshed.append("ui"))
    session.add_node_from_catalog("placeholder")
    host.execute("edit.undo", target=CommandTarget.GLOBAL)
    assert refreshed == ["ui"]
    assert session.can_undo is False


def test_run_pipeline_disabled_without_hook() -> None:
    host = CommandHost()
    session = StudioSession(
        project_id="p",
        graph=load_template_graph("tmpl-sklearn-iris"),
    )
    host.set_session(session)
    ok, reason = host.registry.get("run.pipeline").enabled(host.context())
    assert ok is False
    assert reason is not None
