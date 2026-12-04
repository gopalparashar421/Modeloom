"""Idempotent demo seed universe — single source of IDs for all pages."""

from __future__ import annotations

from modeloom.domain.graph import GraphDocument, PortType
from modeloom.domain.runs import RunStatus
from modeloom.infrastructure.persistence.models import (
    DatasetRecord,
    ModelRecord,
    ProjectRecord,
    RunRecord,
)
from modeloom.infrastructure.persistence.port import PersistencePort

# Stable IDs — pages/templates must reuse these, not invent new ones.
DEMO_PROJECT_ID = "proj-demo-iris"
DEMO_DATASET_ID = "ds-demo-iris"
DEMO_RUN_ID = "run-demo-001"
DEMO_MODEL_ID = "model-demo-rf-v1"
DEMO_DEPLOYMENT_ID = "deploy-demo-local"


def _demo_graph() -> GraphDocument:
    g = GraphDocument(id="graph-demo-iris", name="Iris Classifier")
    g.add_node(
        id="load",
        type_id="placeholder",
        title="Load Data",
        outputs={"out": PortType.DATASET},
    )
    g.add_node(
        id="train",
        type_id="placeholder",
        title="Train",
        inputs={"in": PortType.DATASET},
        outputs={"out": PortType.MODEL},
    )
    return g


def seed_demo_universe(store: PersistencePort) -> None:
    """Insert demo rows if missing; safe to call repeatedly."""
    if store.get_project(DEMO_PROJECT_ID) is None:
        store.save_project(
            ProjectRecord(
                id=DEMO_PROJECT_ID,
                name="Demo — Iris Classifier",
                is_demo=True,
                graph=_demo_graph(),
            )
        )
    existing_ds = {d.id for d in store.list_datasets(DEMO_PROJECT_ID)}
    if DEMO_DATASET_ID not in existing_ds:
        store.save_dataset(
            DatasetRecord(
                id=DEMO_DATASET_ID,
                name="Iris (demo)",
                project_id=DEMO_PROJECT_ID,
                source="sklearn.datasets.load_iris",
                rows=150,
                columns=5,
                is_demo=True,
            )
        )
    existing_runs = {r.id for r in store.list_runs(DEMO_PROJECT_ID)}
    if DEMO_RUN_ID not in existing_runs:
        store.save_run(
            RunRecord(
                id=DEMO_RUN_ID,
                project_id=DEMO_PROJECT_ID,
                name="baseline-rf",
                status=RunStatus.SUCCEEDED,
                metrics={"accuracy": 0.96},
                is_demo=True,
            )
        )
    existing_models = {m.id for m in store.list_models(DEMO_PROJECT_ID)}
    if DEMO_MODEL_ID not in existing_models:
        store.save_model(
            ModelRecord(
                id=DEMO_MODEL_ID,
                project_id=DEMO_PROJECT_ID,
                name="RandomForest",
                version="1",
                source_run_id=DEMO_RUN_ID,
                framework="sklearn",
                status="registered",
                params_summary={"n_estimators": 100},
                is_demo=True,
            )
        )
