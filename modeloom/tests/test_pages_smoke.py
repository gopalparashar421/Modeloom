"""Page builders construct without crashing against fake adapter (Plan 006)."""

from __future__ import annotations

from unittest.mock import MagicMock

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import seed_demo_universe
from modeloom.presentation.pages import (
    build_datasets_page,
    build_deployments_page,
    build_home_page,
    build_registry_page,
    build_settings_page,
)


def test_build_all_platform_pages() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    opened: list[str] = []

    def open_studio(session) -> None:
        opened.append(session.project_id)

    home = build_home_page(store, open_studio=open_studio)
    assert home is not None

    page = MagicMock()
    datasets = build_datasets_page(store, page=page)
    assert datasets is not None

    registry = build_registry_page(store)
    assert registry is not None

    deployments = build_deployments_page()
    assert deployments is not None

    health = BackendHealth(
        status=BackendStatus.READY,
        postgres_ok=True,
        redis_ok=True,
        detail="Backend ready",
    )
    settings = build_settings_page(store, health, page=page)
    assert settings is not None


def test_dependencies_panel_builds() -> None:
    from modeloom.presentation.settings.dependencies import build_dependencies_panel

    store = InMemoryPersistence()
    panel = build_dependencies_panel(store)
    assert panel is not None
