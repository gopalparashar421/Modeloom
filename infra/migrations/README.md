# Schema migrations

ORM / metadata source of truth: **SQLModel** tables in
`modeloom/src/modeloom/infrastructure/persistence/schema.py`.

Schema is applied by **hand-written, numbered** Alembic revisions under
`modeloom/alembic/versions/` — **one revision per table**:

- explicit `op.create_table(...)` column lists (not `Model.__table__.create`)
- `table_exists` / `ensure_index` helpers from
  `modeloom/alembic/alembic_helpers.py` (`from alembic_helpers import …`)
- `op.drop_table(..., if_exists=True)` on downgrade

| Revision | Table | Notes |
|----------|--------|--------|
| `001_projects` | `projects` | Metadata only — **no** graph JSON |
| `002_pipelines` | `pipelines` | **Canonical graph JSON** home |
| `003_datasets` | `datasets` | |
| `004_runs` | `runs` | |
| `005_models` | `models` | |
| `006_app_state` | `app_state` | |

- Do **not** use `alembic revision --autogenerate`.
- New tables: add `007_*.py` (etc.) with the same `table_exists` + `op.create_table` pattern.
- The app entrypoint runs `alembic upgrade head` on every start (idempotent via
  `alembic_version`; helpers cover partial-apply restarts).

**Graph storage:** pipeline graphs only. `ProjectRecord.graph` in the adapter is a
DTO projection of the project's primary `pipelines` row.

If you still have an old revision stamp (`001_init` or projects-with-graph), reset
the Postgres volume (`docker compose down -v`) or stamp to `006_app_state` after
confirming tables match the current schema.
