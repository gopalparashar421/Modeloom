"""SQLModel table definitions — source of truth for numbered Alembic migrations.

Hand-written revisions only (no Alembic --autogenerate). One revision file per
table under `modeloom/alembic/versions/` (`001_projects` … `006_app_state`).
Each migration imports its model and calls `__table__.create` / `__table__.drop`.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Column, DateTime, ForeignKey, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Project(SQLModel, table=True):
    __tablename__ = "projects"

    id: str = Field(sa_column=Column(Text, primary_key=True))
    name: str = Field(sa_column=Column(Text, nullable=False))
    is_demo: bool = Field(default=False, nullable=False)
    graph: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    )
    created_at: datetime = Field(
        default_factory=_utcnow,
        sa_column=Column(
            DateTime(timezone=True),
            nullable=False,
            server_default=text("now()"),
        ),
    )


class Pipeline(SQLModel, table=True):
    __tablename__ = "pipelines"

    id: str = Field(sa_column=Column(Text, primary_key=True))
    project_id: str = Field(
        sa_column=Column(
            Text,
            ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    name: str = Field(sa_column=Column(Text, nullable=False))
    graph: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    )


class Dataset(SQLModel, table=True):
    __tablename__ = "datasets"

    id: str = Field(sa_column=Column(Text, primary_key=True))
    project_id: str = Field(
        sa_column=Column(
            Text,
            ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    name: str = Field(sa_column=Column(Text, nullable=False))
    source: str = Field(default="", sa_column=Column(Text, nullable=False, server_default=""))
    rows: int | None = Field(default=None)
    columns: int | None = Field(default=None)
    is_demo: bool = Field(default=False, nullable=False)


class Run(SQLModel, table=True):
    __tablename__ = "runs"

    id: str = Field(sa_column=Column(Text, primary_key=True))
    project_id: str = Field(
        sa_column=Column(
            Text,
            ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    name: str = Field(sa_column=Column(Text, nullable=False))
    status: str = Field(
        default="queued",
        sa_column=Column(Text, nullable=False, server_default="queued"),
    )
    metrics: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    )
    is_demo: bool = Field(default=False, nullable=False)


class ModelRow(SQLModel, table=True):
    """ORM table `models` (name avoids clashing with Pydantic ModelRecord)."""

    __tablename__ = "models"

    id: str = Field(sa_column=Column(Text, primary_key=True))
    project_id: str = Field(
        sa_column=Column(
            Text,
            ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    name: str = Field(sa_column=Column(Text, nullable=False))
    version: str = Field(
        default="1",
        sa_column=Column(Text, nullable=False, server_default="1"),
    )
    source_run_id: str | None = Field(default=None, sa_column=Column(Text, nullable=True))
    framework: str = Field(
        default="",
        sa_column=Column(Text, nullable=False, server_default=""),
    )
    status: str = Field(
        default="registered",
        sa_column=Column(Text, nullable=False, server_default="registered"),
    )
    params_summary: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    )
    is_demo: bool = Field(default=False, nullable=False)


class AppState(SQLModel, table=True):
    __tablename__ = "app_state"

    key: str = Field(sa_column=Column(Text, primary_key=True))
    value: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    )
