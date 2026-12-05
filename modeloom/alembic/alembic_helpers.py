"""Shared Alembic inspector helpers — keep revision upgrades idempotent.

Version files import these so exists-checks are not copied into each revision.
Alembic stamps prevent re-running finished revisions on container restart; these
helpers make each revision safe under partial failure / re-apply.

Import from version scripts as::

    from alembic_helpers import ensure_index, table_exists
"""

from __future__ import annotations

from typing import Any

import sqlalchemy as sa

from alembic import op


def _resolve_bind(bind: Any | None = None) -> Any:
    if bind is not None:
        return bind
    return op.get_bind()


def table_exists(name: str, bind: Any | None = None) -> bool:
    """Return True if ``name`` is present in the connected schema."""
    inspector = sa.inspect(_resolve_bind(bind))
    return name in inspector.get_table_names()


def index_exists(name: str, bind: Any | None = None) -> bool:
    """Return True if index ``name`` exists (any table in current schema)."""
    bind = _resolve_bind(bind)
    row = bind.execute(
        sa.text(
            """
            SELECT 1
            FROM pg_indexes
            WHERE schemaname = current_schema()
              AND indexname = :name
            LIMIT 1
            """
        ),
        {"name": name},
    ).first()
    return row is not None


def ensure_index(
    name: str,
    table: str,
    columns: list[str],
    *,
    unique: bool = False,
    bind: Any | None = None,
) -> None:
    """Create index if missing."""
    if index_exists(name, bind=bind):
        return
    op.create_index(name, table, columns, unique=unique)
