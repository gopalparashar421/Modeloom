# Schema migrations

Schema is owned by **SQLModel** table models in
`modeloom/src/modeloom/infrastructure/persistence/schema.py`, applied by
**hand-written, numbered** Alembic revisions under `modeloom/alembic/versions/`
— **one revision per table**:

| Revision | Table |
|----------|--------|
| `001_projects` | `projects` |
| `002_pipelines` | `pipelines` |
| `003_datasets` | `datasets` |
| `004_runs` | `runs` |
| `005_models` | `models` |
| `006_app_state` | `app_state` |

- Do **not** use `alembic revision --autogenerate`.
- New tables: add `007_*.py` (etc.) that import the SQLModel and call `__table__.create` / `.drop`.
- The app entrypoint runs `alembic upgrade head` on every start (idempotent via `alembic_version`).

If you still have an old `001_init` stamp from the monolithic migration, reset the
Postgres volume (`docker compose down -v`) or stamp to `006_app_state` after confirming tables exist.
