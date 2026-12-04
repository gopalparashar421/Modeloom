"""Command interface shape (ADR-009) — registry filled in Plan 008."""

from __future__ import annotations

from collections.abc import Callable
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class CommandTarget(StrEnum):
    CANVAS = "canvas"
    NODE = "node"
    EDGE = "edge"
    PORT = "port"
    ROW = "row"
    GLOBAL = "global"


class CommandDef(BaseModel):
    id: str
    label: str
    icon: str | None = None
    shortcut: str | None = None
    target_kinds: list[CommandTarget] = Field(default_factory=list)
    # Enablement is application-layer; domain only stores the contract shape.
    description: str | None = None


CommandHandler = Callable[[dict[str, Any]], None]
