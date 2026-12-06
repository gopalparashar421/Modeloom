"""PersistencePort app_state get/set (Plan 006 M5 / critic M-003)."""

from __future__ import annotations

from modeloom.infrastructure.persistence import InMemoryPersistence


def test_app_state_missing_key_returns_empty_dict() -> None:
    store = InMemoryPersistence()
    assert store.get_app_state("settings.general") == {}


def test_app_state_round_trip() -> None:
    store = InMemoryPersistence()
    store.set_app_state("settings.general", {"confirm_before_delete": True})
    assert store.get_app_state("settings.general") == {"confirm_before_delete": True}
    # Isolation: pack key untouched
    assert store.get_app_state("settings.pack_install_state") == {}


def test_app_state_overwrite() -> None:
    store = InMemoryPersistence()
    store.set_app_state("settings.general", {"confirm_before_delete": True})
    store.set_app_state("settings.general", {"confirm_before_delete": False})
    assert store.get_app_state("settings.general") == {"confirm_before_delete": False}
