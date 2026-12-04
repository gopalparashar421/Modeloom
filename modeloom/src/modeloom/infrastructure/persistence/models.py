"""Persistence DTOs shared by adapters."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from modeloom.domain.graph import GraphDocument
from modeloom.domain.runs import RunStatus


class ProjectRecord(BaseModel):
    id: str
    name: str
    graph: GraphDocument
    is_demo: bool = False


class DatasetRecord(BaseModel):
    id: str
    name: str
    project_id: str
    source: str = ""
    rows: int | None = None
    columns: int | None = None
    is_demo: bool = False


class RunRecord(BaseModel):
    id: str
    project_id: str
    name: str
    status: RunStatus = RunStatus.QUEUED
    metrics: dict[str, float] = Field(default_factory=dict)
    is_demo: bool = False


class ModelRecord(BaseModel):
    id: str
    project_id: str
    name: str
    version: str = "1"
    source_run_id: str | None = None
    framework: str = ""
    status: str = "registered"
    params_summary: dict[str, Any] = Field(default_factory=dict)
    is_demo: bool = False
