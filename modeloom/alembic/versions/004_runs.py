"""004 — Create runs table (SQLModel).

Revision ID: 004_runs
Revises: 003_datasets
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import Run

revision: str = "004_runs"
down_revision: str | Sequence[str] | None = "003_datasets"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    Run.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    Run.__table__.drop(bind=op.get_bind(), checkfirst=True)
