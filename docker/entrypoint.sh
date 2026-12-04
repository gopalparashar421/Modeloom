#!/bin/sh
# Idempotent migrate-on-start, then Flet web (ADR-014).
set -e

echo "[modeloom] Running alembic upgrade head…"
python -m modeloom.infrastructure.persistence.migrate

echo "[modeloom] Seeding demo universe (idempotent)…"
python -m modeloom.infrastructure.persistence.seed_cli

echo "[modeloom] Starting Flet web on :8550…"
# Force pure web server (no desktop client) inside containers.
export FLET_FORCE_WEB_SERVER=true
exec python -c "import flet as ft; from modeloom.presentation.app import main; ft.run(main, view=ft.AppView.WEB_BROWSER, host='0.0.0.0', port=8550, name='modeloom')"
