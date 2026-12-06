"""Postgres-backed persistence via SQLModel + sync psycopg (ADR-014).

Graph JSON is stored on **pipelines** (canonical home). ``ProjectRecord.graph`` is
the DTO projection of the project's primary pipeline row.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import and_, func
from sqlalchemy.engine import Engine
from sqlmodel import Session, col, select

from modeloom.domain.graph import GraphDocument
from modeloom.infrastructure.persistence.db_urls import database_url_from_env
from modeloom.infrastructure.persistence.engine import make_engine
from modeloom.infrastructure.persistence.errors import PersistenceError
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)
from modeloom.infrastructure.persistence.schema import (
    AppState,
    Dataset,
    ModelRow,
    Pipeline,
    Project,
    Run,
)


def default_pipeline_id(project_id: str) -> str:
    """Stable primary pipeline id when the graph document has no id yet."""
    return f"{project_id}:main"


def project_orm_rows(project: ProjectRecord) -> tuple[Project, Pipeline]:
    """Map a ``ProjectRecord`` DTO onto SQLModel table rows (not yet session-bound)."""
    pipeline_id = project.graph.id or default_pipeline_id(project.id)
    proj = Project(id=project.id, name=project.name, is_demo=project.is_demo)
    pipe = Pipeline(
        id=pipeline_id,
        project_id=project.id,
        name=project.graph.name or project.name,
        graph=project.graph.model_dump(mode="json"),
    )
    return proj, pipe


def project_from_orm(project: Project, pipeline: Pipeline | None) -> ProjectRecord:
    if pipeline is None:
        graph: GraphDocument | dict[str, Any] = GraphDocument(
            id=default_pipeline_id(project.id),
            name=project.name,
        )
    else:
        graph = pipeline.graph
    return ProjectRecord.model_validate(
        {
            "id": project.id,
            "name": project.name,
            "is_demo": project.is_demo,
            "graph": graph,
        }
    )


class PostgresPersistence:
    """Implements PersistencePort using SQLModel sessions over sync psycopg."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    @classmethod
    def from_env(cls, dsn: str | None = None) -> PostgresPersistence:
        url = dsn if dsn is not None else database_url_from_env()
        return cls(make_engine(url))

    def close(self) -> None:
        self._engine.dispose()

    def save_project(self, project: ProjectRecord) -> None:
        proj_row, pipe_row = project_orm_rows(project)
        with Session(self._engine) as session:
            existing_proj = session.get(Project, proj_row.id)
            if existing_proj is None:
                session.add(proj_row)
            else:
                existing_proj.name = proj_row.name
                existing_proj.is_demo = proj_row.is_demo

            existing_pipe = session.get(Pipeline, pipe_row.id)
            if existing_pipe is None:
                session.add(pipe_row)
            else:
                existing_pipe.project_id = pipe_row.project_id
                existing_pipe.name = pipe_row.name
                existing_pipe.graph = pipe_row.graph
            session.commit()

    def get_project(self, project_id: str) -> ProjectRecord | None:
        with Session(self._engine) as session:
            project = session.get(Project, project_id)
            if project is None:
                return None
            pipeline = session.exec(
                select(Pipeline).where(Pipeline.project_id == project_id).order_by(col(Pipeline.id))
            ).first()
            return project_from_orm(project, pipeline)

    def list_projects(self) -> list[ProjectRecord]:
        """Load projects with primary pipeline in one query (no N+1)."""
        with Session(self._engine) as session:
            first_pipe = (
                select(Pipeline.project_id, func.min(Pipeline.id).label("pipe_id"))
                .group_by(Pipeline.project_id)
                .subquery()
            )
            rows = session.exec(
                select(Project, Pipeline)
                .outerjoin(first_pipe, first_pipe.c.project_id == Project.id)
                .outerjoin(
                    Pipeline,
                    and_(
                        Pipeline.id == first_pipe.c.pipe_id,
                        Pipeline.project_id == Project.id,
                    ),
                )
                .order_by(col(Project.id))
            ).all()
            return [project_from_orm(project, pipeline) for project, pipeline in rows]

    def list_datasets(self, project_id: str | None = None) -> list[DatasetRecord]:
        with Session(self._engine) as session:
            stmt = select(Dataset).order_by(col(Dataset.id))
            if project_id is not None:
                stmt = stmt.where(Dataset.project_id == project_id)
            return [DatasetRecord.model_validate(row.model_dump()) for row in session.exec(stmt)]

    def list_runs(self, project_id: str | None = None) -> list[RunRecord]:
        with Session(self._engine) as session:
            stmt = select(Run).order_by(col(Run.id))
            if project_id is not None:
                stmt = stmt.where(Run.project_id == project_id)
            return [_run_from_orm(row) for row in session.exec(stmt)]

    def list_models(self, project_id: str | None = None) -> list[ModelRecord]:
        with Session(self._engine) as session:
            stmt = select(ModelRow).order_by(col(ModelRow.id))
            if project_id is not None:
                stmt = stmt.where(ModelRow.project_id == project_id)
            return [_model_from_orm(row) for row in session.exec(stmt)]

    def save_dataset(self, dataset: DatasetRecord) -> None:
        data = dataset.model_dump(mode="json")
        with Session(self._engine) as session:
            if session.get(Project, data["project_id"]) is None:
                raise PersistenceError(f"unknown project {data['project_id']!r}")
            row = session.get(Dataset, data["id"])
            if row is None:
                session.add(Dataset(**data))
            else:
                row.project_id = data["project_id"]
                row.name = data["name"]
                row.source = data["source"]
                row.rows = data["rows"]
                row.columns = data["columns"]
                row.is_demo = data["is_demo"]
            session.commit()

    def save_run(self, run: RunRecord) -> None:
        data = run.model_dump(mode="json")
        with Session(self._engine) as session:
            row = session.get(Run, data["id"])
            if row is None:
                session.add(Run(**data))
            else:
                row.project_id = data["project_id"]
                row.name = data["name"]
                row.status = data["status"]
                row.metrics = data["metrics"]
                row.is_demo = data["is_demo"]
            session.commit()

    def save_model(self, model: ModelRecord) -> None:
        data = model.model_dump(mode="json")
        with Session(self._engine) as session:
            row = session.get(ModelRow, data["id"])
            if row is None:
                session.add(ModelRow(**data))
            else:
                row.project_id = data["project_id"]
                row.name = data["name"]
                row.version = data["version"]
                row.source_run_id = data["source_run_id"]
                row.framework = data["framework"]
                row.status = data["status"]
                row.params_summary = data["params_summary"]
                row.is_demo = data["is_demo"]
            session.commit()

    def get_app_state(self, key: str) -> dict[str, Any]:
        with Session(self._engine) as session:
            row = session.get(AppState, key)
            if row is None:
                return {}
            return dict(row.value or {})

    def set_app_state(self, key: str, value: dict[str, Any]) -> None:
        with Session(self._engine) as session:
            row = session.get(AppState, key)
            if row is None:
                session.add(AppState(key=key, value=dict(value)))
            else:
                row.value = dict(value)
            session.commit()


def _run_from_orm(row: Run) -> RunRecord:
    return RunRecord.model_validate(row.model_dump())


def _model_from_orm(row: ModelRow) -> ModelRecord:
    return ModelRecord.model_validate(row.model_dump())
