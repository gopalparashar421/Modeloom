"""Flet application entry (compose web primary)."""

from __future__ import annotations

import logging
import os

import flet as ft
from dotenv import load_dotenv

from modeloom.application.backend_health import BackendHealth
from modeloom.application.health_probes import refresh_backend_health
from modeloom.application.logging_config import configure_logging, log_event
from modeloom.presentation.shell import build_shell

logger = logging.getLogger("modeloom")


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
    build_shell(page, health)
    session_id = getattr(page.session, "id", None) or id(page.session)
    log_event(logger, "app_started", flet_version=ft.__version__, session_id=session_id)


def run(*, web: bool = True) -> None:
    view = ft.AppView.WEB_BROWSER if web else ft.AppView.FLET_APP
    # Empty name → app at / (name="modeloom" would 404 / with FastAPI detail:Not Found)
    ft.run(main, view=view)
