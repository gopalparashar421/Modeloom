"""Postgres-backed persistence via asyncpg (ADR-014). Sync port facade for app/seed."""

from __future__ import annotations

import asyncio
import json
import threading
from typing import Any

import asyncpg

from modeloom.infrastructure.persistence.db_urls import asyncpg_dsn
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)


def project_to_params(project: ProjectRecord) -> tuple[str, str, bool, str]:
    return (
        project.id,
        project.name,
        project.is_demo,
        json.dumps(project.graph.model_dump(mode="json")),
    )


def project_from_row(row: dict[str, Any]) -> ProjectRecord:
    graph = row["graph"]
    if isinstance(graph, str):
        graph = json.loads(graph)
    return ProjectRecord.model_validate(
        {
            "id": row["id"],
            "name": row["name"],
            "is_demo": row["is_demo"],
            "graph": graph,
        }
    )


def _json_field(value: Any) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value)


class _AsyncRunner:
    """One dedicated loop for the asyncpg pool (sync PersistencePort callers)."""

    def __init__(self) -> None:
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)
        self._thread.start()

    def run(self, coro: Any) -> Any:
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        return future.result()

    def stop(self) -> None:
        self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(timeout=5)


class PostgresPersistence:
    """Implements PersistencePort using asyncpg under a sync facade."""

    def __init__(self, pool: asyncpg.Pool, runner: _AsyncRunner) -> None:
        self._pool = pool
        self._runner = runner

    @classmethod
    def from_env(cls, dsn: str | None = None) -> PostgresPersistence:
        runner = _AsyncRunner()

        async def _open() -> asyncpg.Pool:
            return await asyncpg.create_pool(
                dsn=asyncpg_dsn(dsn),
                min_size=1,
                max_size=5,
            )

        pool = runner.run(_open())
        return cls(pool, runner)

    def close(self) -> None:
        async def _close() -> None:
            await self._pool.close()

        try:
            self._runner.run(_close())
        finally:
            self._runner.stop()

    def save_project(self, project: ProjectRecord) -> None:
        params = project_to_params(project)
        self._runner.run(
            self._execute(
                """
                INSERT INTO projects (id, name, is_demo, graph)
                VALUES ($1, $2, $3, $4::jsonb)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    is_demo = EXCLUDED.is_demo,
                    graph = EXCLUDED.graph
                """,
                *params,
            )
        )

    def get_project(self, project_id: str) -> ProjectRecord | None:
        row = self._runner.run(self._fetchrow("SELECT * FROM projects WHERE id = $1", project_id))
        return project_from_row(dict(row)) if row else None

    def list_projects(self) -> list[ProjectRecord]:
        rows = self._runner.run(self._fetch("SELECT * FROM projects ORDER BY id"))
        return [project_from_row(dict(r)) for r in rows]

    def list_datasets(self, project_id: str | None = None) -> list[DatasetRecord]:
        if project_id is None:
            rows = self._runner.run(self._fetch("SELECT * FROM datasets ORDER BY id"))
        else:
            rows = self._runner.run(
                self._fetch(
                    "SELECT * FROM datasets WHERE project_id = $1 ORDER BY id",
                    project_id,
                )
            )
        return [DatasetRecord.model_validate(dict(r)) for r in rows]

    def list_runs(self, project_id: str | None = None) -> list[RunRecord]:
        if project_id is None:
            rows = self._runner.run(self._fetch("SELECT * FROM runs ORDER BY id"))
        else:
            rows = self._runner.run(
                self._fetch(
                    "SELECT * FROM runs WHERE project_id = $1 ORDER BY id",
                    project_id,
                )
            )
        return [_run_from_row(dict(r)) for r in rows]

    def list_models(self, project_id: str | None = None) -> list[ModelRecord]:
        if project_id is None:
            rows = self._runner.run(self._fetch("SELECT * FROM models ORDER BY id"))
        else:
            rows = self._runner.run(
                self._fetch(
                    "SELECT * FROM models WHERE project_id = $1 ORDER BY id",
                    project_id,
                )
            )
        return [_model_from_row(dict(r)) for r in rows]

    def save_dataset(self, dataset: DatasetRecord) -> None:
        data = dataset.model_dump(mode="json")
        self._runner.run(
            self._execute(
                """
                INSERT INTO datasets (id, project_id, name, source, rows, columns, is_demo)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                ON CONFLICT (id) DO UPDATE SET
                    project_id = EXCLUDED.project_id,
                    name = EXCLUDED.name,
                    source = EXCLUDED.source,
                    rows = EXCLUDED.rows,
                    columns = EXCLUDED.columns,
                    is_demo = EXCLUDED.is_demo
                """,
                data["id"],
                data["project_id"],
                data["name"],
                data["source"],
                data["rows"],
                data["columns"],
                data["is_demo"],
            )
        )

    def save_run(self, run: RunRecord) -> None:
        data = run.model_dump(mode="json")
        self._runner.run(
            self._execute(
                """
                INSERT INTO runs (id, project_id, name, status, metrics, is_demo)
                VALUES ($1, $2, $3, $4, $5::jsonb, $6)
                ON CONFLICT (id) DO UPDATE SET
                    project_id = EXCLUDED.project_id,
                    name = EXCLUDED.name,
                    status = EXCLUDED.status,
                    metrics = EXCLUDED.metrics,
                    is_demo = EXCLUDED.is_demo
                """,
                data["id"],
                data["project_id"],
                data["name"],
                data["status"],
                _json_field(data["metrics"]),
                data["is_demo"],
            )
        )

    def save_model(self, model: ModelRecord) -> None:
        data = model.model_dump(mode="json")
        self._runner.run(
            self._execute(
                """
                INSERT INTO models (
                    id, project_id, name, version, source_run_id,
                    framework, status, params_summary, is_demo
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8::jsonb, $9)
                ON CONFLICT (id) DO UPDATE SET
                    project_id = EXCLUDED.project_id,
                    name = EXCLUDED.name,
                    version = EXCLUDED.version,
                    source_run_id = EXCLUDED.source_run_id,
                    framework = EXCLUDED.framework,
                    status = EXCLUDED.status,
                    params_summary = EXCLUDED.params_summary,
                    is_demo = EXCLUDED.is_demo
                """,
                data["id"],
                data["project_id"],
                data["name"],
                data["version"],
                data["source_run_id"],
                data["framework"],
                data["status"],
                _json_field(data["params_summary"]),
                data["is_demo"],
            )
        )

    async def _execute(self, sql: str, *args: Any) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(sql, *args)

    async def _fetchrow(self, sql: str, *args: Any) -> asyncpg.Record | None:
        async with self._pool.acquire() as conn:
            return await conn.fetchrow(sql, *args)

    async def _fetch(self, sql: str, *args: Any) -> list[asyncpg.Record]:
        async with self._pool.acquire() as conn:
            return await conn.fetch(sql, *args)


def _run_from_row(row: dict[str, Any]) -> RunRecord:
    metrics = row.get("metrics") or {}
    if isinstance(metrics, str):
        metrics = json.loads(metrics)
    return RunRecord.model_validate({**row, "metrics": metrics})


def _model_from_row(row: dict[str, Any]) -> ModelRecord:
    params = row.get("params_summary") or {}
    if isinstance(params, str):
        params = json.loads(params)
    return ModelRecord.model_validate({**row, "params_summary": params})
