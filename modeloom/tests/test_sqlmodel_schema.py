"""SQLModel tables + numbered Alembic revisions."""

from __future__ import annotations

from pathlib import Path

from sqlmodel import SQLModel

from modeloom.infrastructure.persistence import schema as schema_mod

VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"

# One hand-written revision per table, in FK-safe order.
EXPECTED_REVISIONS = (
    ("001_projects.py", "001_projects", None, "projects"),
    ("002_pipelines.py", "002_pipelines", "001_projects", "pipelines"),
    ("003_datasets.py", "003_datasets", "002_pipelines", "datasets"),
    ("004_runs.py", "004_runs", "003_datasets", "runs"),
    ("005_models.py", "005_models", "004_runs", "models"),
    ("006_app_state.py", "006_app_state", "005_models", "app_state"),
)


def test_schema_registers_expected_tables() -> None:
    assert schema_mod.Project.__tablename__ == "projects"
    assert "graph" not in schema_mod.Project.model_fields
    assert "graph" in schema_mod.Pipeline.model_fields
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

    for filename, revision, down, table in EXPECTED_REVISIONS:
        text = (VERSIONS / filename).read_text(encoding="utf-8")
        assert f'revision: str = "{revision}"' in text
        if down is None:
            assert "down_revision: str | None = None" in text
        else:
            assert f'down_revision: str | None = "{down}"' in text
        assert "op.create_table(" in text
        assert f'"{table}"' in text or f"'{table}'" in text
        assert "table_exists(" in text
        assert "op.drop_table(" in text
        assert ".__table__.create" not in text
        assert "SQLModel.metadata.create_all" not in text
        assert "CREATE TABLE IF NOT EXISTS" not in text
