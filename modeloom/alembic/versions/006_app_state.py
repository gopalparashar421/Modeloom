"""App state — key/value JSON bag for installer flags and similar.

Revision ID: 006_app_state
Revises: 005_models
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic_helpers import table_exists
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "006_app_state"
down_revision: str | None = "005_models"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    if not table_exists("app_state"):
        op.create_table(
            "app_state",
            sa.Column("key", sa.Text(), primary_key=True, nullable=False),
            sa.Column(
                "value",
                JSONB(),
                nullable=False,
                server_default=sa.text("'{}'::jsonb"),
            ),
        )


def downgrade() -> None:
    op.drop_table("app_state", if_exists=True)
