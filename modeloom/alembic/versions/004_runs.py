"""Runs — project-scoped run rows + metrics JSON.

Revision ID: 004_runs
Revises: 003_datasets
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import ensure_index, table_exists
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "004_runs"
down_revision: str | None = "003_datasets"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("runs"):
        op.create_table(
            "runs",
            sa.Column("id", sa.Text(), primary_key=True, nullable=False),
            sa.Column(
                "project_id",
                sa.Text(),
                sa.ForeignKey("projects.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column("status", sa.Text(), nullable=False, server_default="queued"),
            sa.Column(
                "metrics",
                JSONB(),
                nullable=False,
                server_default=sa.text("'{}'::jsonb"),
            ),
            sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        )
    ensure_index("ix_runs_project_id", "runs", ["project_id"])


def downgrade() -> None:
    op.drop_table("runs", if_exists=True)
