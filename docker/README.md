# Docker / first-run

## Product vs interim

| Path | Status |
|------|--------|
| **Product (target):** first-run **onboarding** — BYO Postgres URL *or* create-database; app starts **Redis + workers** via the **Docker SDK for Python** (ADR-015 / roadmap E10) | Planned |
| **Interim (today):** `docker compose` at the **repo root** for developers — Postgres + Redis + app | Current |

Once E10 lands, Compose is expected to shrink toward **app image / optional dev services**; product Redis/workers lifecycle moves into the app. In-stack Compose services still talk over **Docker DNS** (`postgres`, `redis`) — not `127.0.0.1`.

## Stack (interim Compose)

| Service | Role |
|---------|------|
| `postgres` | Durable metadata — `postgres:18-alpine` (volume at `/var/lib/postgresql`); **dev convenience** until onboarding owns DB connection |
| `redis` | Celery / run-event broker — `redis:8-alpine` (ADR-007); **product target:** app-started via Docker SDK |
| `app` | Flet web UI; entrypoint runs `alembic upgrade head` then serves |

Migrating from Postgres &lt;18: recreate the `modeloom_pgdata` volume (seed is idempotent). PG18 will not start against an old `.../data` mount.

## Image stages (`Dockerfile`)

| Stage | Compose | Role |
|-------|---------|------|
| `base` | — | Python 3.14 slim + venv + `libpq5` |
| `builder` | — | `uv sync --frozen` (deps cached separately from app source) |
| `prod` | `docker-compose.yml` (`target: prod`) | Lean runtime |
| `dev` | `docker-compose.dev.yml` (`target: dev`) | + Flutter / Xvfb / socat for `flet debug` |

Apt and `uv` caches use BuildKit mount caches for faster rebuilds.

## First run (prod-style image)

```bash
cp .env.example .env   # optional — compose has safe defaults
docker compose up --build
```

- App UI: `http://localhost:${MODELOOM_PORT:-8550}`
- Migrations + demo seed run automatically on every app start (idempotent).
- Flet logs: set `FLET_LOG_LEVEL=DEBUG` (or `INFO`) in `.env` / compose.
- `PYTHONUNBUFFERED=1` so container logs flush immediately.

## Dev overlay (`flet debug` + Flutter DevTools)

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
# or: task compose-dev
```

Builds the **`dev`** stage. Default mode is **`flet run --web`** with `PollingObserver` hot-reload (Docker Desktop bind mounts do not deliver inotify). UI: `http://localhost:${MODELOOM_PORT:-8550}`.

| Piece | Role |
|-------|------|
| `docker-compose.dev.yml` | `target: dev`, bind-mounts, optional DevTools port, Flutter/build volumes |
| `docker/entrypoint_dev.sh` | Migrate + seed; web hot-reload or Xvfb + `flet debug` |
| `docker/frontend_dev.py` | `flet run --web` (default) or `flet debug linux` when `MODELOOM_FLET_MODE=debug` |

### Optional: Flutter DevTools (`flet debug`)

```bash
MODELOOM_FLET_MODE=debug docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

First boot downloads a Flutter SDK into `modeloom_flutter_sdk` (slow once). When logs print a DevTools URL, rewrite its port to **`MODELOOM_DEVTOOLS_PORT`** (default `9100`). If packaging fails with `Could not find bin/main.dart in package serious_python`, clear the `modeloom_flet_debug_build` volume and retry, or stay on `MODELOOM_FLET_MODE=run`.

Rebuild when `pyproject.toml` / `uv.lock` change. Source-only edits in compose.dev are bind-mounted (`PYTHONPATH=/app/src`).

### Port clashes with other local apps

| What | Where to change |
|------|-----------------|
| Modeloom UI (`MODELOOM_FLET_MODE=run` web) | `.env` → `MODELOOM_PORT` |
| Flutter DevTools (`MODELOOM_FLET_MODE=debug`) | `.env` → `MODELOOM_DEVTOOLS_PORT` |
| Redis (host publish) | `.env` → `REDIS_HOST_PORT` |
| Postgres (host publish) | `.env` → `POSTGRES_HOST_PORT` |

In debug mode the Flutter UI runs on a virtual display (Xvfb), not on `MODELOOM_PORT` — use DevTools for the element tree.

In-container URLs stay `postgresql+psycopg://…@postgres:5432/…` and `redis://redis:6379/0`.

## Schema

Alembic revisions live in `modeloom/alembic/versions/`. Do not mount raw SQL into Postgres init — the app entrypoint owns upgrades.
