"""Projects — durable project metadata (no graph JSON; graphs live on pipelines).

Revision ID: 001_projects
Revises:
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import ensure_index, table_exists

from alembic import op

revision: str = "001_projects"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("projects"):
        op.create_table(
            "projects",
            sa.Column("id", sa.Text(), primary_key=True, nullable=False),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.text("now()"),
            ),
        )
    ensure_index("ix_projects_is_demo", "projects", ["is_demo"])


def downgrade() -> None:
    op.drop_table("projects", if_exists=True)
