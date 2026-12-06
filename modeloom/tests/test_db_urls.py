"""DATABASE_URL — sole SQLModel/psycopg form, no dialect transformers."""

from __future__ import annotations

import pytest

from modeloom.infrastructure.persistence.db_urls import (
    DATABASE_URL_SCHEME,
    database_url_from_env,
    require_database_url,
)


def test_require_database_url_accepts_psycopg_scheme() -> None:
    assert (
        require_database_url("  postgresql+psycopg://u:p@host/db  ")
        == "postgresql+psycopg://u:p@host/db"
    )


def test_require_database_url_rejects_plain_postgresql() -> None:
    with pytest.raises(RuntimeError, match=r"postgresql\+psycopg://"):
        require_database_url("postgresql://u:p@host/db")
    assert DATABASE_URL_SCHEME == "postgresql+psycopg://"


def test_database_url_from_env_requires_psycopg_scheme(monkeypatch) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://u:p@host/db",
    )
    assert database_url_from_env() == "postgresql+psycopg://u:p@host/db"


def test_database_url_from_env_rejects_plain_postgresql(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@host/db")
    with pytest.raises(RuntimeError, match=r"postgresql\+psycopg://"):
        database_url_from_env()


def test_database_url_from_env_missing(monkeypatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_url_from_env()


def test_no_dialect_transform_helpers() -> None:
    """Plan 012: collapse asyncpg_dsn / alembic_dsn — one URL form only."""
    import modeloom.infrastructure.persistence.db_urls as db_urls

    assert not hasattr(db_urls, "asyncpg_dsn")
    assert not hasattr(db_urls, "alembic_dsn")
