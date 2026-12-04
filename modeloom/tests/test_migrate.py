"""Alembic migrate-on-start helpers (ADR-014)."""

from __future__ import annotations

from modeloom.infrastructure.persistence.migrate import alembic_config_path, upgrade_head


def test_alembic_config_path_exists() -> None:
    path = alembic_config_path()
    assert path.is_file()
    assert path.name == "alembic.ini"


def test_upgrade_head_is_callable() -> None:
    assert callable(upgrade_head)
