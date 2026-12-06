"""Simulated pack install engine for v0.1 (ADR-011)."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from modeloom.application.pack_install import (
    load_pack_install_state,
    save_pack_install_state,
)
from modeloom.domain.packs import PACK_DEFINITIONS
from modeloom.infrastructure.persistence.port import PersistencePort

InstallAction = Literal["install", "upgrade", "remove"]
InstallScenario = Literal["success", "fail"]

_STAGES_INSTALL = ("resolving", "downloading", "installing", "verifying", "done")
_STAGES_REMOVE = ("resolving", "removing", "verifying", "done")


@dataclass(frozen=True)
class SimulatedInstallResult:
    ok: bool
    simulated: bool = True
    cancelled: bool = False
    pack_id: str = ""
    message: str = ""


def run_simulated_install(
    store: PersistencePort,
    *,
    pack_id: str,
    action: InstallAction,
    on_event: Callable[[str, str], None] | None = None,
    should_cancel: Callable[[], bool] | None = None,
    scenario: InstallScenario = "success",
    stage_delay_s: float = 0.0,
) -> SimulatedInstallResult:
    """Run a staged simulated install/upgrade/remove; persists display state."""
    if pack_id == "core":
        raise ValueError("core pack is not removable or reinstallable")
    if pack_id not in PACK_DEFINITIONS:
        raise ValueError(f"unknown pack: {pack_id}")

    stages = _STAGES_REMOVE if action == "remove" else _STAGES_INSTALL
    emit = on_event or (lambda _s, _l: None)
    cancel = should_cancel or (lambda: False)

    for stage in stages:
        if cancel():
            emit("cancelled", f"[simulated] cancelled during {stage}")
            return SimulatedInstallResult(
                ok=False,
                cancelled=True,
                pack_id=pack_id,
                message="cancelled",
            )
        if stage == "done" and scenario == "fail" and action != "remove":
            emit("failed", "[simulated] install failed (deterministic demo failure)")
            _set_pack(store, pack_id, status="missing", version=None)
            return SimulatedInstallResult(
                ok=False,
                pack_id=pack_id,
                message="failed",
            )
        emit(stage, f"[simulated] {action} {pack_id}: {stage}")
        if stage_delay_s > 0 and stage != "done":
            time.sleep(stage_delay_s)

    if action == "remove":
        _set_pack(store, pack_id, status="missing", version=None)
    else:
        _set_pack(
            store,
            pack_id,
            status="simulated-installed",
            version="0.0.0-sim",
        )
    return SimulatedInstallResult(ok=True, pack_id=pack_id, message="done")


def _set_pack(
    store: PersistencePort,
    pack_id: str,
    *,
    status: str,
    version: str | None,
) -> None:
    state = load_pack_install_state(store)
    packs = dict(state.get("packs") or {})
    packs[pack_id] = {"status": status, "version": version, "simulated": True}
    save_pack_install_state(store, {"packs": packs})
