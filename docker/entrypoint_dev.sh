#!/bin/sh
# Dev: migrate + seed, then Flet (debug Linux client by default, or hot-reload web).
set -e

echo "[modeloom] Running alembic upgrade head…"
python -m modeloom.infrastructure.persistence.migrate

echo "[modeloom] Seeding demo universe (idempotent)…"
python -m modeloom.infrastructure.persistence.seed_cli

export MODELOOM_PORT="${MODELOOM_PORT:-8550}"
export MODELOOM_FLET_MODE="${MODELOOM_FLET_MODE:-run}"
export MODELOOM_DDS_PORT="${MODELOOM_DDS_PORT:-8182}"
export MODELOOM_VM_SERVICE_PORT="${MODELOOM_VM_SERVICE_PORT:-8181}"
export MODELOOM_DEVTOOLS_PORT="${MODELOOM_DEVTOOLS_PORT:-9100}"
export FLET_FORCE_WEB_SERVER=true
export FLET_LOG_LEVEL="${FLET_LOG_LEVEL:-debug}"
export PYTHONUNBUFFERED=1
# Non-interactive Flutter / flet CLI prompts inside the container.
export CI=true
export FLET_CLI_NO_RICH_OUTPUT=1

mode="$(echo "$MODELOOM_FLET_MODE" | tr '[:upper:]' '[:lower:]')"

if [ "$mode" = "run" ] || [ "$mode" = "web" ] || [ "$mode" = "hot-reload" ] || [ "$mode" = "hot_reload" ]; then
  echo "[modeloom] Starting Flet web (hot-reload) on :${MODELOOM_PORT}…"
  exec python -u /frontend_dev.py
fi

# Do NOT use xvfb-run here: a background socat becomes its child after `exec`,
# and xvfb-run's `wait` then hangs forever (never launches Python).
export DISPLAY="${DISPLAY:-:99}"
rm -f "/tmp/.X${DISPLAY#:}-lock" 2>/dev/null || true
echo "[modeloom] Starting Xvfb on ${DISPLAY}…"
Xvfb "${DISPLAY}" -screen 0 1920x1080x24 -nolisten tcp &
XVFB_PID=$!
# Give the fake display a moment before Flutter/GTK clients attach.
sleep 1
if ! kill -0 "$XVFB_PID" 2>/dev/null; then
  echo "[modeloom] Xvfb failed to start" >&2
  exit 1
fi

# Flutter DDS binds 127.0.0.1 only — publish a host-reachable port via socat.
echo "[modeloom] Forwarding DevTools 0.0.0.0:${MODELOOM_DEVTOOLS_PORT} → 127.0.0.1:${MODELOOM_DDS_PORT}"
socat "TCP-LISTEN:${MODELOOM_DEVTOOLS_PORT},fork,reuseaddr,bind=0.0.0.0" "TCP:127.0.0.1:${MODELOOM_DDS_PORT}" &

echo "[modeloom] Starting flet debug linux (DevTools via :${MODELOOM_DEVTOOLS_PORT})…"
echo "[modeloom] When Flutter prints a DevTools URL, rewrite its port to ${MODELOOM_DEVTOOLS_PORT}."
exec python -u /frontend_dev.py
