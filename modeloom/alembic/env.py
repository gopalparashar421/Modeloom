"""Alembic environment — sync psycopg via sqlalchemy URL (ADR-014).

Migrations are hand-written and numbered (001_*, 002_*, …) with explicit
`op.create_table` + `table_exists` helpers.
Do **not** use `alembic revision --autogenerate`.
ORM source of truth: SQLModel tables in
`modeloom.infrastructure.persistence.schema` (graphs on pipelines only).

Shared helpers live next to this file (`alembic_helpers.py`); version scripts
import them as ``from alembic_helpers import …`` after this module puts the
script directory on ``sys.path``.
"""

from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import engine_from_config, pool
from sqlmodel import SQLModel

from alembic import context

# Version scripts: `from alembic_helpers import table_exists, ensure_index`
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

# Ensure table models are registered on metadata.
from modeloom.infrastructure.persistence import schema as _schema  # noqa: E402, F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = SQLModel.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # Explicit: never rely on autogenerate compare in offline mode either.
        compare_type=False,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=False,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
