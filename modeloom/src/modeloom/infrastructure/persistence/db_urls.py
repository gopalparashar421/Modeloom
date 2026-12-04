"""Normalize DATABASE_URL for asyncpg vs Alembic/psycopg (ADR-014)."""

from __future__ import annotations

import os


def database_url_from_env() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("DATABASE_URL is required for Postgres persistence")
    return url


def asyncpg_dsn(url: str | None = None) -> str:
    """asyncpg wants postgresql:// (no +driver)."""
    raw = url or database_url_from_env()
    if raw.startswith("postgresql+psycopg://"):
        return "postgresql://" + raw.removeprefix("postgresql+psycopg://")
    if raw.startswith("postgres://"):
        return "postgresql://" + raw.removeprefix("postgres://")
    return raw


def alembic_dsn(url: str | None = None) -> str:
    """Alembic uses sync psycopg — postgresql+psycopg://."""
    raw = url or database_url_from_env()
    if raw.startswith("postgresql+psycopg://"):
        return raw
    if raw.startswith("postgresql://"):
        return "postgresql+psycopg://" + raw.removeprefix("postgresql://")
    if raw.startswith("postgres://"):
        return "postgresql+psycopg://" + raw.removeprefix("postgres://")
    return raw
