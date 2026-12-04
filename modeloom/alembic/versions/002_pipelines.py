"""002 — Create pipelines table (SQLModel).

Revision ID: 002_pipelines
Revises: 001_projects
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import Pipeline

revision: str = "002_pipelines"
down_revision: str | Sequence[str] | None = "001_projects"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    Pipeline.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    Pipeline.__table__.drop(bind=op.get_bind(), checkfirst=True)
