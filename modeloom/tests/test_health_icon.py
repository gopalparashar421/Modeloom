"""Icon-only backend health chrome (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.application.backend_health import BackendStatus
from modeloom.presentation.health_chrome import (
    health_icon_view,
    semantics_chrome_enabled,
    semantics_toggle_tooltip,
)


def test_health_icon_ready_has_ok_color_and_tooltip_not_banner_prose() -> None:
    view = health_icon_view(BackendStatus.READY, detail="Backend ready")
    assert view.tooltip == "Backend ready"
    assert "Backend:" not in (view.tooltip or "")
    assert view.icon_name == "CIRCLE_CHECK"
    assert view.color_key == "ok"


def test_health_icon_unhealthy_and_starting() -> None:
    bad = health_icon_view(BackendStatus.UNHEALTHY, detail="Unhealthy: Redis")
    assert bad.color_key == "danger"
    assert bad.icon_name == "CIRCLE_X"
    assert bad.tooltip == "Unhealthy: Redis"
    starting = health_icon_view(BackendStatus.STARTING, detail="Checking…")
    assert starting.color_key == "warn"
    assert starting.icon_name == "HOURGLASS"


def test_semantics_chrome_enabled_truthy_and_falsy() -> None:
    assert semantics_chrome_enabled("true")
    assert semantics_chrome_enabled("TRUE")
    assert semantics_chrome_enabled("1")
    assert semantics_chrome_enabled("yes")
    assert semantics_chrome_enabled("on")
    assert not semantics_chrome_enabled("0")
    assert not semantics_chrome_enabled("false")
    assert not semantics_chrome_enabled("")
    assert not semantics_chrome_enabled("maybe")


def test_semantics_chrome_enabled_reads_env(monkeypatch) -> None:
    monkeypatch.setenv("MODELOOM_ENABLE_SEMANTICS", "true")
    assert semantics_chrome_enabled()
    monkeypatch.setenv("MODELOOM_ENABLE_SEMANTICS", "0")
    assert not semantics_chrome_enabled()
    monkeypatch.delenv("MODELOOM_ENABLE_SEMANTICS", raising=False)
    assert not semantics_chrome_enabled()


def test_semantics_toggle_tooltip() -> None:
    assert "Enable" in semantics_toggle_tooltip(active=False)
    assert "Disable" in semantics_toggle_tooltip(active=True)
