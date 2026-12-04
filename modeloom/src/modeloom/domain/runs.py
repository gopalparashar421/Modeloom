"""Run / metric event model (ADR-002 stream shapes)."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RunEventKind(StrEnum):
    STATE = "state"
    LOG = "log"
    PROGRESS = "progress"
    METRIC = "metric"


class RunEvent(BaseModel):
    run_id: str
    kind: RunEventKind
    status: RunStatus | None = None
    message: str | None = None
    progress: float | None = None
    metric_name: str | None = None
    metric_value: float | None = None
    node_id: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)
