"""Pack install display state + health guidance (Plan 009 / ADR-011)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from modeloom.application.backend_health import BackendHealth
from modeloom.application.general_settings import (
    PACK_INSTALL_STATE_KEY as PACK_INSTALL_STATE_KEY,
)
from modeloom.domain.packs import PACK_DEFINITIONS, PackDefinition, core_requirement_names
from modeloom.infrastructure.persistence.port import PersistencePort


@dataclass(frozen=True)
class PackRow:
    kind: str  # "core" | "pack"
    pack_id: str
    title: str
    description: str
    status: str  # installed | missing | simulated-installed
    removable: bool
    approx_size_mb: float | None = None
    size_source: str | None = None
    size_as_of: str | None = None
    version: str | None = None
    package_names: tuple[str, ...] = field(default_factory=tuple)
    simulated: bool = False


@dataclass(frozen=True)
class HealthItem:
    id: str
    title: str
    ok: bool
    detail: str
    fix_hint: str


def load_pack_install_state(store: PersistencePort) -> dict[str, Any]:
    stored = store.get_app_state(PACK_INSTALL_STATE_KEY)
    if not stored:
        return {"packs": {}}
    packs = stored.get("packs")
    if not isinstance(packs, dict):
        return {"packs": {}}
    return {"packs": dict(packs)}


def save_pack_install_state(store: PersistencePort, state: dict[str, Any]) -> None:
    packs = state.get("packs") if isinstance(state, dict) else {}
    if not isinstance(packs, dict):
        packs = {}
    store.set_app_state(PACK_INSTALL_STATE_KEY, {"packs": packs})


def list_pack_rows(store: PersistencePort) -> list[PackRow]:
    state = load_pack_install_state(store)
    core_names = core_requirement_names()
    rows: list[PackRow] = [
        PackRow(
            kind="core",
            pack_id="core",
            title="Core",
            description="Always installed — Flet UI, Celery/Redis clients, Postgres stack",
            status="installed",
            removable=False,
            version="bundled",
            package_names=core_names,
            simulated=False,
        )
    ]
    for pack_id in sorted(PACK_DEFINITIONS.keys()):
        definition: PackDefinition = PACK_DEFINITIONS[pack_id]
        entry = state["packs"].get(pack_id) or {}
        status = str(entry.get("status") or "missing")
        if status not in {"missing", "simulated-installed", "installed"}:
            status = "missing"
        version = entry.get("version")
        rows.append(
            PackRow(
                kind="pack",
                pack_id=pack_id,
                title=definition.title,
                description=definition.description,
                status=status,
                removable=True,
                approx_size_mb=definition.approx_size_mb,
                size_source=definition.size_source,
                size_as_of=definition.size_as_of,
                version=str(version) if version else None,
                simulated=status == "simulated-installed",
            )
        )
    return rows


def backend_health_items(health: BackendHealth) -> list[HealthItem]:
    """Live probe summary with concrete fix hints (ADR-007)."""
    compose = "docker compose up -d"
    return [
        HealthItem(
            id="postgres",
            title="Postgres",
            ok=health.postgres_ok,
            detail="Accepts connections / migrate-ready"
            if health.postgres_ok
            else "Unreachable or not migrate-ready",
            fix_hint=f"Ensure DATABASE_URL is set, then `{compose}` (Postgres service).",
        ),
        HealthItem(
            id="redis",
            title="Redis",
            ok=health.redis_ok,
            detail="PING ok" if health.redis_ok else "PING failed",
            fix_hint=f"Start Redis via `{compose}` from the repo root.",
        ),
        HealthItem(
            id="workers",
            title="Celery workers",
            ok=False,
            detail="Workers arrive with real execution in v0.2 — not probed in v0.1.",
            fix_hint="No action in v0.1. From v0.2 the app starts workers via Docker SDK.",
        ),
    ]
