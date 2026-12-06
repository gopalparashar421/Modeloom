"""Shared SQLModel engine factory (ADR-014)."""

from __future__ import annotations

from sqlalchemy.engine import Engine
from sqlmodel import create_engine

from modeloom.infrastructure.persistence.db_urls import (
    database_url_from_env,
    require_database_url,
)


def make_engine(
    url: str | None = None,
    *,
    connect_timeout: int = 10,
) -> Engine:
    """Build a sync SQLAlchemy engine for ``postgresql+psycopg://`` URLs."""
    dsn = database_url_from_env() if url is None else require_database_url(url)
    return create_engine(
        dsn,
        pool_pre_ping=True,
        connect_args={"connect_timeout": connect_timeout},
    )
