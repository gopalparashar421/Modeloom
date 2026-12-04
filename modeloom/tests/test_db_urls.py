"""DATABASE_URL dialect helpers."""

from __future__ import annotations

from modeloom.infrastructure.persistence.db_urls import alembic_dsn, asyncpg_dsn


def test_asyncpg_strips_psycopg_driver() -> None:
    assert asyncpg_dsn("postgresql+psycopg://u:p@host/db") == "postgresql://u:p@host/db"


def test_alembic_adds_psycopg_driver() -> None:
    assert alembic_dsn("postgresql://u:p@host/db") == "postgresql+psycopg://u:p@host/db"
