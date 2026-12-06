"""General settings via app_state key settings.general (Plan 006 M5)."""

from __future__ import annotations

from modeloom.application.general_settings import (
    GENERAL_SETTINGS_KEY,
    default_general_settings,
    load_general_settings,
    save_general_settings,
)
from modeloom.infrastructure.persistence import InMemoryPersistence


def test_general_settings_key_constant() -> None:
    assert GENERAL_SETTINGS_KEY == "settings.general"


def test_load_defaults_when_empty() -> None:
    store = InMemoryPersistence()
    settings = load_general_settings(store)
    assert settings == default_general_settings()
    assert "confirm_before_delete" in settings


def test_save_and_load_round_trip() -> None:
    store = InMemoryPersistence()
    save_general_settings(store, {"confirm_before_delete": False})
    assert load_general_settings(store)["confirm_before_delete"] is False
    # Must not write pack install state
    assert store.get_app_state("settings.pack_install_state") == {}
