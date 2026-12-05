"""Models — registry rows linked to a project (and optional source run).

Revision ID: 005_models
Revises: 004_runs
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import ensure_index, table_exists
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "005_models"
down_revision: str | None = "004_runs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("models"):
        op.create_table(
            "models",
            sa.Column("id", sa.Text(), primary_key=True, nullable=False),
            sa.Column(
                "project_id",
                sa.Text(),
                sa.ForeignKey("projects.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column("version", sa.Text(), nullable=False, server_default="1"),
            sa.Column("source_run_id", sa.Text(), nullable=True),
            sa.Column("framework", sa.Text(), nullable=False, server_default=""),
            sa.Column("status", sa.Text(), nullable=False, server_default="registered"),
            sa.Column(
                "params_summary",
                JSONB(),
                nullable=False,
                server_default=sa.text("'{}'::jsonb"),
            ),
            sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        )
    ensure_index("ix_models_project_id", "models", ["project_id"])


def downgrade() -> None:
    op.drop_table("models", if_exists=True)
