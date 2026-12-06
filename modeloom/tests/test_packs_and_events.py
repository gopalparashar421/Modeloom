"""Pack definitions + run-event model (domain 3a)."""

from __future__ import annotations

from modeloom.domain import packs as packs_mod
from modeloom.domain.packs import (
    PACK_DEFINITIONS,
    core_requirement_names,
    optional_dependency_extra_names,
    pack_extra_names,
    pyproject_toml_path,
)
from modeloom.domain.runs import RunEvent, RunEventKind, RunStatus


def test_pack_extras_match_pyproject_tomllib() -> None:
    assert pyproject_toml_path().is_file()
    from_defs = set(pack_extra_names())
    from_toml = optional_dependency_extra_names()
    assert from_defs == from_toml
    for pack_id, definition in PACK_DEFINITIONS.items():
        assert definition.extra_name == pack_id


def test_core_packages_from_pyproject_tomllib() -> None:
    names = core_requirement_names()
    assert "flet" in names
    assert "sqlmodel" in names
    assert "asyncpg" not in names  # Plan 012: sole driver is psycopg
    assert "psycopg" in names  # psycopg[binary] normalizes to psycopg
    assert "opentelemetry-api" in names
    assert "supabase" not in names
    # Module alias stays in sync with the tomllib reader.
    assert names == packs_mod.CORE_PACKAGE_NAMES


def test_run_event_round_trip() -> None:
    event = RunEvent(
        run_id="run-1",
        kind=RunEventKind.STATE,
        status=RunStatus.RUNNING,
        message="started",
    )
    data = event.model_dump(mode="json")
    restored = RunEvent.model_validate(data)
    assert restored.run_id == "run-1"
    assert restored.kind == RunEventKind.STATE
    assert restored.status == RunStatus.RUNNING
