"""Idempotent Alembic upgrade for app entrypoint (ADR-014)."""

from __future__ import annotations

import logging
from pathlib import Path

from alembic.config import Config

from alembic import command
from modeloom.infrastructure.persistence.db_urls import (
    database_url_from_env,
    require_database_url,
)

logger = logging.getLogger("modeloom.migrate")


def alembic_config_path() -> Path:
    # modeloom/src/modeloom/infrastructure/persistence/migrate.py → modeloom/
    package_root = Path(__file__).resolve().parents[4]
    return package_root / "alembic.ini"


def make_alembic_config(*, database_url: str | None = None) -> Config:
    cfg = Config(str(alembic_config_path()))
    url = (
        require_database_url(database_url) if database_url is not None else database_url_from_env()
    )
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


def upgrade_head(*, database_url: str | None = None) -> None:
    """Run `alembic upgrade head`. Safe to call on every process start."""
    cfg = make_alembic_config(database_url=database_url)
    logger.info("Running alembic upgrade head")
    command.upgrade(cfg, "head")
    logger.info("Migrations at head")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    upgrade_head()


if __name__ == "__main__":
    main()
