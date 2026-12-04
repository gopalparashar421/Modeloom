"""006 — Create app_state table (SQLModel).

Revision ID: 006_app_state
Revises: 005_models
Create Date: 2026-12-04
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op
from modeloom.infrastructure.persistence.schema import AppState

revision: str = "006_app_state"
down_revision: str | Sequence[str] | None = "005_models"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    AppState.__table__.create(bind=op.get_bind(), checkfirst=True)


def downgrade() -> None:
    AppState.__table__.drop(bind=op.get_bind(), checkfirst=True)
