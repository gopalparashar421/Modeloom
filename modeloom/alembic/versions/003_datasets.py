"""003 — Create datasets table (SQLModel).

Revision ID: 003_datasets
Revises: 002_pipelines
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import Dataset

revision: str = "003_datasets"
down_revision: str | Sequence[str] | None = "002_pipelines"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    Dataset.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    Dataset.__table__.drop(bind=op.get_bind(), checkfirst=True)
