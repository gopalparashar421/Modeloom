# Docker / first-run

`docker compose` at the **repo root** is the primary way to run Modeloom (ADR-001 / ADR-014). Containers talk over **Docker DNS** (`postgres`, `redis`) — not `127.0.0.1`.

## Stack

| Service | Role |
|---------|------|
| `postgres` | Durable metadata (Alembic-managed schema) |
| `redis` | Celery / run-event broker (ADR-007) |
| `app` | Flet web UI; entrypoint runs `alembic upgrade head` then serves |

## First run (prod-style image)

```bash
cp .env.example .env   # optional — compose has safe defaults
docker compose up --build
```

- App UI: `http://localhost:${MODELOOM_PORT:-8550}`
- Migrations + demo seed run automatically on every app start (idempotent).
- Flet logs: set `FLET_LOG_LEVEL=DEBUG` (or `INFO`) in `.env` / compose.
- `PYTHONUNBUFFERED=1` so container logs flush immediately.

## Dev overlay (hot-reload + verbose Flet logs)

Docker Desktop bind mounts do **not** deliver inotify, so stock `flet run` never reloads. `docker/frontend_dev.py` forces watchdog’s `PollingObserver`, then runs `flet run --recursive --web`.

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
# or: task compose-dev
```

| Piece | Role |
|-------|------|
| `docker-compose.dev.yml` | Bind-mounts `modeloom/src` (+ alembic/main), `FLET_LOG_LEVEL=debug`, `PYTHONUNBUFFERED` |
| `docker/entrypoint_dev.sh` | Migrate + seed, then start the polling Flet CLI |
| `docker/frontend_dev.py` | `PollingObserver` patch + `flet run --recursive` |

Edit Python under `modeloom/src/` on the host; the container should restart the Flet process on change. Rebuild the image when `pyproject.toml` / lock deps change.

### Port clashes with other local apps

| What | Where to change |
|------|-----------------|
| Modeloom UI | `.env` → `MODELOOM_PORT` |
| Redis (host publish) | `.env` → `REDIS_HOST_PORT` |
| Postgres (host publish) | `.env` → `POSTGRES_HOST_PORT` |

In-container URLs stay `postgresql://…@postgres:5432/…` and `redis://redis:6379/0`.

## Schema

Alembic revisions live in `modeloom/alembic/versions/`. Do not mount raw SQL into Postgres init — the app entrypoint owns upgrades.
