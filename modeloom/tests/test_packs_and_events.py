"""Pack definitions + run-event model (domain 3a)."""

from __future__ import annotations

from modeloom.domain.packs import CORE_PACKAGE_NAMES, PACK_DEFINITIONS, pack_extra_names
from modeloom.domain.runs import RunEvent, RunEventKind, RunStatus


def test_pack_extras_match_expected_set() -> None:
    names = set(pack_extra_names())
    assert names == {
        "data",
        "ml",
        "dl",
        "rl",
        "tuning",
        "versioning",
        "deploy",
        "all",
    }
    assert "data" in PACK_DEFINITIONS
    assert PACK_DEFINITIONS["ml"].extra_name == "ml"


def test_core_packages_enumerated() -> None:
    assert CORE_PACKAGE_NAMES == (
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
    assert "supabase" not in CORE_PACKAGE_NAMES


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
