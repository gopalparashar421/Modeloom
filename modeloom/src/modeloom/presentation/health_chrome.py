"""Icon-only backend health presentation (Plan 011 — Lucide names for shadcn)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from modeloom.application.backend_health import BackendStatus

_TRUTHY = frozenset({"1", "true", "yes", "on"})


@dataclass(frozen=True)
class HealthIconView:
    icon_name: str
    color_key: str
    tooltip: str


def health_icon_view(status: BackendStatus, *, detail: str) -> HealthIconView:
    """Map health status to Lucide icon name + token color; detail is tooltip-only."""
    if status is BackendStatus.READY:
        return HealthIconView(
            icon_name="CIRCLE_CHECK",
            color_key="ok",
            tooltip=detail,
        )
    if status is BackendStatus.STARTING:
        return HealthIconView(
            icon_name="HOURGLASS",
            color_key="warn",
            tooltip=detail,
        )
    return HealthIconView(
        icon_name="CIRCLE_X",
        color_key="danger",
        tooltip=detail,
    )


def semantics_chrome_enabled(value: str | None = None) -> bool:
    """True when MODELOOM_ENABLE_SEMANTICS is a truthy flag (1/true/yes/on)."""
    raw = os.environ.get("MODELOOM_ENABLE_SEMANTICS", "") if value is None else value
    return raw.strip().lower() in _TRUTHY


def semantics_toggle_tooltip(*, active: bool) -> str:
    """Tooltip copy for the semantics debugger chrome toggle."""
    return "Disable semantics debugger" if active else "Enable semantics debugger"
