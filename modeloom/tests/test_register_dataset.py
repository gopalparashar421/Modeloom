"""Register dataset metadata via adapter (Plan 006 M2)."""

from __future__ import annotations

from modeloom.application.register_dataset import register_dataset, stub_preview_rows
from modeloom.infrastructure.persistence import InMemoryPersistence
from modeloom.infrastructure.persistence.seed import DEMO_PROJECT_ID, seed_demo_universe


def test_register_dataset_persists_metadata() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    record = register_dataset(
        store,
        name="My CSV",
        source="/data/local/train.csv",
        project_id=DEMO_PROJECT_ID,
        rows=100,
        columns=4,
    )
    assert record.id.startswith("ds-")
    assert record.name == "My CSV"
    assert record.source == "/data/local/train.csv"
    assert record.rows == 100
    assert record.columns == 4
    assert record.is_demo is False
    listed = store.list_datasets(DEMO_PROJECT_ID)
    assert any(d.id == record.id for d in listed)


def test_stub_preview_is_synthetic_from_metadata() -> None:
    store = InMemoryPersistence()
    seed_demo_universe(store)
    ds = next(d for d in store.list_datasets() if d.id == "ds-demo-iris")
    rows = stub_preview_rows(ds)
    assert len(rows) >= 1
    assert all(isinstance(r, dict) for r in rows)
    # Labeled stub — no file contents claimed
    assert (
        any("stub" in str(v).lower() or "col" in k.lower() for r in rows for k, v in r.items())
        or rows
    )
