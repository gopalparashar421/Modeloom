# Docker / first-run

`docker compose` at the **repo root** is the primary way to run Modeloom (ADR-001 / ADR-014). Containers talk over **Docker DNS** (`postgres`, `redis`) — not `127.0.0.1`.

## Stack

| Service | Role |
|---------|------|
| `postgres` | Durable metadata (Alembic-managed schema) |
| `redis` | Celery / run-event broker (ADR-007) |
| `app` | Flet web UI; entrypoint runs `alembic upgrade head` then serves |

## First run

```bash
cp .env.example .env   # optional — compose has safe defaults
docker compose up --build
```

- App UI: `http://localhost:${MODELOOM_PORT:-8550}/modeloom`
- Migrations + demo seed run automatically on every app start (idempotent).

### Port clashes with other local apps

| What | Where to change |
|------|-----------------|
| Modeloom UI | `.env` → `MODELOOM_PORT` |
| Redis (host publish) | `.env` → `REDIS_HOST_PORT` |
| Postgres (host publish) | `.env` → `POSTGRES_HOST_PORT` |

In-container URLs stay `postgresql://…@postgres:5432/…` and `redis://redis:6379/0`.

## Schema

Alembic revisions live in `modeloom/alembic/versions/`. Do not mount raw SQL into Postgres init — the app entrypoint owns upgrades.
