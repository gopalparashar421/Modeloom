#!/bin/sh
# Idempotent migrate-on-start, then Flet web (ADR-014).
set -e

echo "[modeloom] Running alembic upgrade head…"
python -m modeloom.infrastructure.persistence.migrate

echo "[modeloom] Seeding demo universe (idempotent)…"
python -m modeloom.infrastructure.persistence.seed_cli

export MODELOOM_PORT="${MODELOOM_PORT:-8550}"
echo "[modeloom] Starting Flet web on :${MODELOOM_PORT}…"
# Force pure web server (no desktop client) inside containers.
export FLET_FORCE_WEB_SERVER=true
# Flet framework logs (DEBUG|INFO|WARNING|ERROR). Default INFO in compose.
export FLET_LOG_LEVEL="${FLET_LOG_LEVEL:-INFO}"
# Line-buffered Python so docker logs show Flet/uvicorn output immediately.
export PYTHONUNBUFFERED=1
# Serve at / — do not set name= (that mounts under /<name> and 404s /).
exec python -u -c "import os, flet as ft; from modeloom.presentation.app import main; ft.run(main, view=ft.AppView.WEB_BROWSER, host='0.0.0.0', port=int(os.environ['MODELOOM_PORT']))"
