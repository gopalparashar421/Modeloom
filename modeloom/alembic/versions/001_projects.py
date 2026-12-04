"""001 — Create projects table (SQLModel).

Revision ID: 001_projects
Revises:
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import Project

revision: str = "001_projects"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    Project.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    Project.__table__.drop(bind=op.get_bind(), checkfirst=True)
