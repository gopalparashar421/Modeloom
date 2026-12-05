"""Icon-only backend health chrome (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.application.backend_health import BackendStatus
from modeloom.presentation.health_chrome import health_icon_view


def test_health_icon_ready_has_ok_color_and_tooltip_not_banner_prose() -> None:
    view = health_icon_view(BackendStatus.READY, detail="Backend ready")
    assert view.tooltip == "Backend ready"
    assert "Backend:" not in (view.tooltip or "")
    assert view.icon_name  # non-empty Material icon name
    assert view.color_key == "ok"


def test_health_icon_unhealthy_and_starting() -> None:
    bad = health_icon_view(BackendStatus.UNHEALTHY, detail="Unhealthy: Redis")
    assert bad.color_key == "danger"
    assert bad.tooltip == "Unhealthy: Redis"
    starting = health_icon_view(BackendStatus.STARTING, detail="Checking…")
    assert starting.color_key == "warn"
