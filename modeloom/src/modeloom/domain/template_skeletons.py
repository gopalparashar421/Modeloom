"""Backward-compatible aliases for Plan 002 M5 catalog tests.

Canonical builders live in ``modeloom.domain.templates``. Prefer that package
for new code (Plan 005).
"""

from __future__ import annotations

from modeloom.domain.graph import GraphDocument
from modeloom.domain.templates.builders import (
    build_sklearn_template,
    build_torch_template,
    build_torchrl_template,
)

build_sklearn_skeleton = build_sklearn_template
build_torch_skeleton = build_torch_template
build_torchrl_skeleton = build_torchrl_template

SKLEARN_SKELETON = build_sklearn_skeleton()
TORCH_SKELETON = build_torch_skeleton()
TORCHRL_SKELETON = build_torchrl_skeleton()


def all_skeletons() -> list[GraphDocument]:
    return [SKLEARN_SKELETON, TORCH_SKELETON, TORCHRL_SKELETON]
