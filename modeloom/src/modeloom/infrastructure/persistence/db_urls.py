"""DATABASE_URL — sole SQLModel/psycopg form (ADR-014).

No dialect transformers: app, Alembic, and health all use
``postgresql+psycopg://`` as written in the environment.
"""

from __future__ import annotations

import os

DATABASE_URL_SCHEME = "postgresql+psycopg://"


def require_database_url(url: str) -> str:
    """Validate and return a stripped ``postgresql+psycopg://`` URL."""
    cleaned = url.strip()
    if not cleaned:
        raise RuntimeError("DATABASE_URL is required for Postgres persistence")
    if not cleaned.startswith(DATABASE_URL_SCHEME):
        raise RuntimeError(
            f"DATABASE_URL must start with {DATABASE_URL_SCHEME} "
            "(sole SQLModel/psycopg driver — no dialect rewriting)"
        )
    return cleaned


def database_url_from_env() -> str:
    return require_database_url(os.environ.get("DATABASE_URL", ""))
