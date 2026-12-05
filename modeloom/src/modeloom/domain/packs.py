"""Dependency pack definitions for Settings → Dependencies (ADR-011).

``PACK_DEFINITIONS`` holds UI metadata (title, description, size estimates).
Extra *names* must stay 1:1 with ``[project.optional-dependencies]`` in
``modeloom/pyproject.toml`` — verified via ``tomllib`` (see tests).

Core requirement names are read from ``[project].dependencies`` the same way so
the installer/health surfaces cannot drift from the lock source.
"""

from __future__ import annotations

import re
import tomllib
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field

_REQ_NAME = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)")


def pyproject_toml_path() -> Path:
    # domain/packs.py → modeloom/src/modeloom/domain → modeloom/
    return Path(__file__).resolve().parents[3] / "pyproject.toml"


def _requirement_name(spec: str) -> str:
    """Strip markers/extras/version from a PEP 508 requirement string."""
    head = spec.split(";", 1)[0].strip()
    match = _REQ_NAME.match(head)
    if not match:
        raise ValueError(f"unparseable requirement: {spec!r}")
    return match.group(1).lower().replace("_", "-")


@lru_cache(maxsize=1)
def _load_pyproject() -> dict:
    path = pyproject_toml_path()
    with path.open("rb") as fh:
        return tomllib.load(fh)


def optional_dependency_extra_names() -> frozenset[str]:
    """Extra names declared in pyproject.toml optional-dependencies."""
    data = _load_pyproject()
    extras = data["project"]["optional-dependencies"]
    return frozenset(extras.keys())


def core_requirement_names() -> tuple[str, ...]:
    """Normalized direct Core dependency names from pyproject.toml."""
    data = _load_pyproject()
    names = [_requirement_name(spec) for spec in data["project"]["dependencies"]]
    return tuple(sorted(set(names)))


class PackDefinition(BaseModel):
    id: str
    extra_name: str
    title: str
    description: str
    approx_size_mb: float
    size_source: str = Field(description="Where the size estimate came from")
    size_as_of: str = Field(description="ISO date for the size estimate")


PACK_DEFINITIONS: dict[str, PackDefinition] = {
    "data": PackDefinition(
        id="data",
        extra_name="data",
        title="Data",
        description="Shared execution foundation (numpy, pandas, joblib, …)",
        approx_size_mb=150,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "ml": PackDefinition(
        id="ml",
        extra_name="ml",
        title="Machine Learning",
        description="scikit-learn and classical ML stack",
        approx_size_mb=400,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "dl": PackDefinition(
        id="dl",
        extra_name="dl",
        title="Deep Learning",
        description="PyTorch and related DL tooling",
        approx_size_mb=2500,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "rl": PackDefinition(
        id="rl",
        extra_name="rl",
        title="Reinforcement Learning",
        description="TorchRL + Gymnasium",
        approx_size_mb=800,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "tuning": PackDefinition(
        id="tuning",
        extra_name="tuning",
        title="Tuning",
        description="Optuna hyperparameter optimization",
        approx_size_mb=50,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "versioning": PackDefinition(
        id="versioning",
        extra_name="versioning",
        title="Versioning",
        description="DVC data/model versioning",
        approx_size_mb=80,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "deploy": PackDefinition(
        id="deploy",
        extra_name="deploy",
        title="Deploy",
        description="FastAPI serving + Evidently monitoring",
        approx_size_mb=200,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
    "all": PackDefinition(
        id="all",
        extra_name="all",
        title="All packs",
        description="Convenience extra installing every framework pack",
        approx_size_mb=4000,
        size_source="hand estimate",
        size_as_of="2026-12-04",
    ),
}


def pack_extra_names() -> list[str]:
    return sorted(PACK_DEFINITIONS.keys())


# Lazy tuple so import stays cheap; resolved on first attribute access via helper.
def __getattr__(name: str) -> object:
    if name == "CORE_PACKAGE_NAMES":
        return core_requirement_names()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
