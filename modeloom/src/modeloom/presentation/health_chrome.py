"""Icon-only backend health presentation (Plan 011 Phase A)."""

from __future__ import annotations

from dataclasses import dataclass

from modeloom.application.backend_health import BackendStatus


@dataclass(frozen=True)
class HealthIconView:
    icon_name: str
    color_key: str
    tooltip: str


def health_icon_view(status: BackendStatus, *, detail: str) -> HealthIconView:
    """Map health status to icon + token color key; detail is tooltip-only."""
    if status is BackendStatus.READY:
        return HealthIconView(
            icon_name="CHECK_CIRCLE",
            color_key="ok",
            tooltip=detail,
        )
    if status is BackendStatus.STARTING:
        return HealthIconView(
            icon_name="HOURGLASS_EMPTY",
            color_key="warn",
            tooltip=detail,
        )
    return HealthIconView(
        icon_name="ERROR",
        color_key="danger",
        tooltip=detail,
    )
