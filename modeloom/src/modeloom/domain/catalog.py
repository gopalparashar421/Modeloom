"""Minimal catalog stub (3a) — full starter inventory is Milestone 5 / 3b."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from modeloom.domain.graph import PortType


class ParamSchema(BaseModel):
    name: str
    param_type: str
    default: Any = None
    minimum: float | None = None
    maximum: float | None = None
    help: str = ""
    api_mapping: str = Field(
        default="",
        description="Anticipated real-library API counterpart",
    )


class NodeTypeDef(BaseModel):
    type_id: str
    title: str
    category: str
    compound: bool = False
    inputs: dict[str, PortType] = Field(default_factory=dict)
    outputs: dict[str, PortType] = Field(default_factory=dict)
    params: list[ParamSchema] = Field(default_factory=list)


# Stub only — replaced/extended in Plan 002 Milestone 5 after Plan 005 sketches.
STUB_CATALOG: dict[str, NodeTypeDef] = {
    "placeholder": NodeTypeDef(
        type_id="placeholder",
        title="Placeholder",
        category="Advanced",
        inputs={"in": PortType.ANY},
        outputs={"out": PortType.ANY},
        params=[
            ParamSchema(
                name="note",
                param_type="string",
                default="",
                help="Stub node until catalog 3b lands",
                api_mapping="UI-only",
            )
        ],
    )
}
