"""005 — Create models table (SQLModel).

Revision ID: 005_models
Revises: 004_runs
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import ModelRow

revision: str = "005_models"
down_revision: str | Sequence[str] | None = "004_runs"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    ModelRow.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    ModelRow.__table__.drop(bind=op.get_bind(), checkfirst=True)
