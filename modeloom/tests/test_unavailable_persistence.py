"""UnavailablePersistence keeps shell bootable when Postgres is down."""

from __future__ import annotations

import pytest

from modeloom.application.backend_health import BackendHealth, BackendStatus
from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence import PersistenceError, ProjectRecord
from modeloom.infrastructure.persistence.unavailable import UnavailablePersistence
from modeloom.presentation.app import open_app_store


def test_unavailable_lists_empty_writes_raise() -> None:
    store = UnavailablePersistence()
    assert store.list_projects() == []
    assert store.get_app_state("settings.general") == {}
    with pytest.raises(PersistenceError, match="docker compose"):
        store.save_project(
            ProjectRecord(
                id="p",
                name="n",
                graph=GraphDocument(id="g", name="g"),
            )
        )


def test_open_app_store_falls_back_when_postgres_unreachable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(*_args: object, **_kwargs: object) -> object:
        raise OSError("connection refused")

    monkeypatch.setattr(
        "modeloom.presentation.app.PostgresPersistence.from_env",
        boom,
    )
    health = BackendHealth(
        status=BackendStatus.READY,
        postgres_ok=True,
        redis_ok=True,
        detail="was ready",
    )
    store = open_app_store(health)
    assert isinstance(store, UnavailablePersistence)
    assert health.postgres_ok is False
    assert health.status is BackendStatus.UNHEALTHY
