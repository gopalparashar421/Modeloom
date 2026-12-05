"""Option A URL routing helpers (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.presentation.routes import AppRoute, resolve_app_route


def test_resolve_app_route_known_paths() -> None:
    assert resolve_app_route("/studio") is AppRoute.STUDIO
    assert resolve_app_route("/settings") is AppRoute.SETTINGS


def test_resolve_app_route_unknown_defaults_home() -> None:
    assert resolve_app_route("/") is AppRoute.HOME
    assert resolve_app_route("/nope") is AppRoute.HOME
    assert resolve_app_route("") is AppRoute.HOME
