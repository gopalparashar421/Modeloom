"""Plan 009 — pack install state + simulated installer (TDD)."""

from __future__ import annotations

import pytest

from modeloom.domain.packs import PACK_DEFINITIONS, core_requirement_names
from modeloom.infrastructure.persistence.memory import InMemoryPersistence


def test_pack_rows_core_pinned_and_packs_listed() -> None:
    from modeloom.application.pack_install import list_pack_rows

    store = InMemoryPersistence()
    rows = list_pack_rows(store)
    assert rows[0].kind == "core"
    assert rows[0].removable is False
    assert set(rows[0].package_names) == set(core_requirement_names())
    pack_ids = [r.pack_id for r in rows if r.kind == "pack"]
    assert set(pack_ids) == set(PACK_DEFINITIONS)
    assert "supabase" not in rows[0].package_names
    assert "asyncpg" not in rows[0].package_names


def test_simulated_install_persists_and_labels() -> None:
    from modeloom.application.pack_install import (
        PACK_INSTALL_STATE_KEY,
        list_pack_rows,
        load_pack_install_state,
    )
    from modeloom.infrastructure.installer.simulated import run_simulated_install

    store = InMemoryPersistence()
    events: list[tuple[str, str]] = []

    def on_event(stage: str, line: str) -> None:
        events.append((stage, line))

    result = run_simulated_install(
        store,
        pack_id="ml",
        action="install",
        on_event=on_event,
    )
    assert result.ok is True
    assert result.simulated is True
    state = load_pack_install_state(store)
    assert state["packs"]["ml"]["status"] == "simulated-installed"
    assert store.get_app_state(PACK_INSTALL_STATE_KEY)["packs"]["ml"]["status"] == (
        "simulated-installed"
    )
    row = next(r for r in list_pack_rows(store) if r.pack_id == "ml")
    assert row.status == "simulated-installed"
    assert any(s == "done" for s, _ in events)
    assert all("simulated" in line.lower() or s in {"done", "failed"} for s, line in events)


def test_simulated_failure_is_deterministic_and_retryable() -> None:
    from modeloom.application.pack_install import list_pack_rows
    from modeloom.infrastructure.installer.simulated import run_simulated_install

    store = InMemoryPersistence()
    fail = run_simulated_install(
        store,
        pack_id="ml",
        action="install",
        scenario="fail",
    )
    assert fail.ok is False
    assert fail.simulated is True
    row = next(r for r in list_pack_rows(store) if r.pack_id == "ml")
    assert row.status == "missing"
    ok = run_simulated_install(store, pack_id="ml", action="install", scenario="success")
    assert ok.ok is True
    row2 = next(r for r in list_pack_rows(store) if r.pack_id == "ml")
    assert row2.status == "simulated-installed"


def test_cancel_stops_before_done() -> None:
    from modeloom.infrastructure.installer.simulated import run_simulated_install

    store = InMemoryPersistence()
    cancel = {"flag": False}
    stages: list[str] = []

    def on_event(stage: str, _line: str) -> None:
        stages.append(stage)
        if stage == "downloading":
            cancel["flag"] = True

    result = run_simulated_install(
        store,
        pack_id="data",
        action="install",
        on_event=on_event,
        should_cancel=lambda: cancel["flag"],
    )
    assert result.ok is False
    assert result.cancelled is True
    assert "done" not in stages


def test_core_cannot_be_removed() -> None:
    from modeloom.infrastructure.installer.simulated import run_simulated_install

    store = InMemoryPersistence()
    with pytest.raises(ValueError, match="core"):
        run_simulated_install(store, pack_id="core", action="remove")


def test_health_guidance_strings() -> None:
    from modeloom.application.backend_health import BackendHealth
    from modeloom.application.pack_install import backend_health_items

    health = BackendHealth()
    health.refresh_from_flags(postgres_ok=False, redis_ok=True)
    items = backend_health_items(health)
    by_id = {i.id: i for i in items}
    assert by_id["postgres"].ok is False
    assert "docker compose" in by_id["postgres"].fix_hint.lower()
    assert by_id["redis"].ok is True
    assert by_id["workers"].ok is False
    assert "v0.2" in by_id["workers"].detail
