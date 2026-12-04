"""SQLModel table metadata is the schema source for numbered Alembic migrations."""

from __future__ import annotations

from pathlib import Path

from sqlmodel import SQLModel

from modeloom.infrastructure.persistence import schema as schema_mod

VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"

# One hand-written revision per table, in FK-safe order.
EXPECTED_REVISIONS = (
    ("001_projects.py", "001_projects", None, "projects", "Project"),
    ("002_pipelines.py", "002_pipelines", "001_projects", "pipelines", "Pipeline"),
    ("003_datasets.py", "003_datasets", "002_pipelines", "datasets", "Dataset"),
    ("004_runs.py", "004_runs", "003_datasets", "runs", "Run"),
    ("005_models.py", "005_models", "004_runs", "models", "ModelRow"),
    ("006_app_state.py", "006_app_state", "005_models", "app_state", "AppState"),
)


def test_schema_registers_expected_tables() -> None:
    assert schema_mod.Project.__tablename__ == "projects"
    names = set(SQLModel.metadata.tables)
    assert names == {
        "projects",
        "pipelines",
        "datasets",
        "runs",
        "models",
        "app_state",
    }


def test_one_numbered_migration_per_model() -> None:
    files = sorted(p.name for p in VERSIONS.glob("*.py") if p.name != "__init__.py")
    assert files == [row[0] for row in EXPECTED_REVISIONS]

    for filename, revision, down, table, model_name in EXPECTED_REVISIONS:
        text = (VERSIONS / filename).read_text(encoding="utf-8")
        assert f'revision: str = "{revision}"' in text
        if down is None:
            assert "down_revision: Union[str, Sequence[str], None] = None" in text
        else:
            assert f'down_revision: Union[str, Sequence[str], None] = "{down}"' in text
        assert f"schema.{model_name}" in text or f"schema import {model_name}" in text
        assert ".__table__.create" in text
        assert ".__table__.drop" in text
        assert "CREATE TABLE IF NOT EXISTS" not in text
        assert "SQLModel.metadata.create_all" not in text
        assert table in text or model_name in text
