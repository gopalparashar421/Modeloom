"""General settings persisted under app_state key settings.general (Plan 006 M5)."""

from __future__ import annotations

from typing import Any

from modeloom.infrastructure.persistence.port import PersistencePort

GENERAL_SETTINGS_KEY = "settings.general"
PACK_INSTALL_STATE_KEY = "settings.pack_install_state"  # Plan 009 only — never write here


def default_general_settings() -> dict[str, Any]:
    return {"confirm_before_delete": True}


def load_general_settings(store: PersistencePort) -> dict[str, Any]:
    stored = store.get_app_state(GENERAL_SETTINGS_KEY)
    if not stored:
        return default_general_settings()
    merged = default_general_settings()
    merged.update(stored)
    return merged


def save_general_settings(store: PersistencePort, settings: dict[str, Any]) -> None:
    """Persist General prefs only — never touches settings.pack_install_state."""
    allowed = default_general_settings()
    payload = {k: settings.get(k, allowed[k]) for k in allowed}
    store.set_app_state(GENERAL_SETTINGS_KEY, payload)
