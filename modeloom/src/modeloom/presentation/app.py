"""Flet application entry (compose web primary)."""

from __future__ import annotations

import logging
import os

import flet as ft
from dotenv import load_dotenv

from modeloom.application.backend_health import BackendHealth
from modeloom.application.health_probes import refresh_backend_health
from modeloom.application.logging_config import configure_logging, log_event
from modeloom.infrastructure.persistence.port import PersistencePort
from modeloom.infrastructure.persistence.postgres_adapter import PostgresPersistence
from modeloom.infrastructure.persistence.unavailable import UnavailablePersistence
from modeloom.presentation.shell import build_shell

logger = logging.getLogger("modeloom")


def open_app_store(health: BackendHealth) -> PersistencePort:
    """Open Postgres when reachable; otherwise unavailable stub so the shell still boots."""
    try:
        store = PostgresPersistence.from_env()
        store.list_projects()  # force a real connection before handing to UI
        return store
    except Exception:
        logger.exception("Postgres persistence unavailable at startup")
        health.refresh_from_flags(postgres_ok=False, redis_ok=health.redis_ok)
        return UnavailablePersistence()


def main(page: ft.Page) -> None:
    load_dotenv()
    debug = os.getenv("FLET_LOG_LEVEL", "INFO").strip().upper() == "DEBUG"
    configure_logging(debug=debug)
    health = BackendHealth()
    try:
        refresh_backend_health(health)
    except Exception:
        logger.exception("Backend health probe failed")
        health.refresh_from_flags(postgres_ok=False, redis_ok=False)
    store = open_app_store(health)
    build_shell(page, health, store)
    session_id = getattr(page.session, "id", None) or id(page.session)
    log_event(logger, "app_started", flet_version=ft.__version__, session_id=session_id)


def run(*, web: bool = True) -> None:
    view = ft.AppView.WEB_BROWSER if web else ft.AppView.FLET_APP
    # Empty name → app at / (name="modeloom" would 404 / with FastAPI detail:Not Found)
    ft.run(main, view=view)
