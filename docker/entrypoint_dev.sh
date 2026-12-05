#!/bin/sh
# Dev: migrate + seed, then Flet with PollingObserver hot-reload.
set -e

echo "[modeloom] Running alembic upgrade head…"
python -m modeloom.infrastructure.persistence.migrate

echo "[modeloom] Seeding demo universe (idempotent)…"
python -m modeloom.infrastructure.persistence.seed_cli

export MODELOOM_PORT="${MODELOOM_PORT:-8550}"
export FLET_FORCE_WEB_SERVER=true
export FLET_LOG_LEVEL="${FLET_LOG_LEVEL:-debug}"
export PYTHONUNBUFFERED=1

echo "[modeloom] Starting Flet web (dev / hot-reload) on :${MODELOOM_PORT}…"
exec python -u /frontend_dev.py
