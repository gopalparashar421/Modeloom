"""Health probes must work with/without a running asyncio loop (Flet sessions)."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock, patch

from modeloom.application.health_probes import probe_postgres


def test_probe_postgres_false_without_dsn(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert probe_postgres() is False


def test_probe_postgres_uses_sync_driver(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@postgres:5432/db")
    mock_conn = MagicMock()
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_conn
    mock_cm.__exit__.return_value = False

    with patch("psycopg.connect", return_value=mock_cm) as connect:
        assert probe_postgres() is True
        connect.assert_called_once()
        mock_conn.execute.assert_called_once_with("SELECT 1")


def test_probe_postgres_safe_inside_running_loop(monkeypatch) -> None:
    """Regression: asyncio.run inside Flet session left '_ping' unawaited."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@postgres:5432/db")
    mock_conn = MagicMock()
    mock_cm = MagicMock()
    mock_cm.__enter__.return_value = mock_conn
    mock_cm.__exit__.return_value = False

    async def _inside() -> bool:
        with patch("psycopg.connect", return_value=mock_cm):
            return probe_postgres()

    assert asyncio.run(_inside()) is True
