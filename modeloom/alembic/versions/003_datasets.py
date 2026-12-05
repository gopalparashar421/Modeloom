"""Datasets — project-scoped dataset metadata.

Revision ID: 003_datasets
Revises: 002_pipelines
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import ensure_index, table_exists

from alembic import op

revision: str = "003_datasets"
down_revision: str | None = "002_pipelines"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("datasets"):
        op.create_table(
            "datasets",
            sa.Column("id", sa.Text(), primary_key=True, nullable=False),
            sa.Column(
                "project_id",
                sa.Text(),
                sa.ForeignKey("projects.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("name", sa.Text(), nullable=False),
            sa.Column("source", sa.Text(), nullable=False, server_default=""),
            sa.Column("rows", sa.Integer(), nullable=True),
            sa.Column("columns", sa.Integer(), nullable=True),
            sa.Column("is_demo", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        )
    ensure_index("ix_datasets_project_id", "datasets", ["project_id"])


def downgrade() -> None:
    op.drop_table("datasets", if_exists=True)
