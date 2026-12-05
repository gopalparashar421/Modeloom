"""Pipelines — canonical graph JSON store (Plan 002 / ADR-014).

Revision ID: 002_pipelines
Revises: 001_projects
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import ensure_index, table_exists
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "002_pipelines"
down_revision: str | None = "001_projects"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("pipelines"):
        op.create_table(
            "pipelines",
            sa.Column("id", sa.Text(), primary_key=True, nullable=False),
            sa.Column(
                "project_id",
                sa.Text(),
                sa.ForeignKey("projects.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column(
                "graph",
                JSONB(),
                nullable=False,
                server_default=sa.text("'{}'::jsonb"),
            ),
        )
    ensure_index("ix_pipelines_project_id", "pipelines", ["project_id"])


def downgrade() -> None:
    op.drop_table("pipelines", if_exists=True)
