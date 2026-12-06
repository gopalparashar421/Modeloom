"""Health probes must work with/without a running asyncio loop (Flet sessions)."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock, patch

import pytest

from modeloom.application.health_probes import (
    probe_postgres,
    reset_postgres_probe_engine,
)


@pytest.fixture(autouse=True)
def _clear_probe_engine() -> None:
    reset_postgres_probe_engine()
    yield
    reset_postgres_probe_engine()


def test_probe_postgres_false_without_dsn(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert probe_postgres() is False


def test_probe_postgres_uses_sqlmodel_engine(monkeypatch) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://u:p@postgres:5432/db",
    )
    mock_session = MagicMock()
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_session
    mock_cm.__exit__.return_value = False
    mock_engine = MagicMock()

    with (
        patch(
            "modeloom.application.health_probes.make_engine",
            return_value=mock_engine,
        ) as make_engine,
        patch(
            "modeloom.application.health_probes.Session",
            return_value=mock_cm,
        ),
    ):
        assert probe_postgres() is True
        make_engine.assert_called_once()
        mock_session.exec.assert_called_once()
        mock_engine.dispose.assert_not_called()


def test_probe_postgres_reuses_cached_engine(monkeypatch) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://u:p@postgres:5432/db",
    )
    mock_session = MagicMock()
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_session
    mock_cm.__exit__.return_value = False
    mock_engine = MagicMock()

    with (
        patch(
            "modeloom.application.health_probes.make_engine",
            return_value=mock_engine,
        ) as make_engine,
        patch(
            "modeloom.application.health_probes.Session",
            return_value=mock_cm,
        ),
    ):
        assert probe_postgres() is True
        assert probe_postgres() is True
        make_engine.assert_called_once()
        assert mock_session.exec.call_count == 2


def test_probe_postgres_safe_inside_running_loop(monkeypatch) -> None:
    """Regression: must stay sync — no asyncio.run inside Flet session."""
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://u:p@postgres:5432/db",
    )
    mock_session = MagicMock()
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_session
    mock_cm.__exit__.return_value = False
    mock_engine = MagicMock()

    async def _inside() -> bool:
        with (
            patch(
                "modeloom.application.health_probes.make_engine",
                return_value=mock_engine,
            ),
            patch(
                "modeloom.application.health_probes.Session",
                return_value=mock_cm,
            ),
        ):
            return probe_postgres()

    assert asyncio.run(_inside()) is True
