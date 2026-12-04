"""Dependency pack definitions — mirror pyproject optional-dependencies 1:1."""

from __future__ import annotations

from pydantic import BaseModel, Field

# Keep in sync with modeloom/pyproject.toml [project] dependencies (Core).
CORE_PACKAGE_NAMES: tuple[str, ...] = (
    "flet",
    "flet-charts",
    "flet-code-editor",
    "flet-web",
    "celery",
    "redis",
    "pydantic",
    "python-dotenv",
    "networkx",
    "alembic",
    "asyncpg",
    "psycopg-binary",
    "sqlmodel",
)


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
