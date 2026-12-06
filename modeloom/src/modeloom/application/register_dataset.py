"""Register dataset metadata + stub preview helpers (Plan 006 M2)."""

from __future__ import annotations

import uuid
from typing import Any

from modeloom.infrastructure.persistence.models import DatasetRecord
from modeloom.infrastructure.persistence.port import PersistencePort


def register_dataset(
    store: PersistencePort,
    *,
    name: str,
    source: str,
    project_id: str,
    rows: int | None = None,
    columns: int | None = None,
) -> DatasetRecord:
    """Persist dataset metadata via the adapter — no file I/O."""
    record = DatasetRecord(
        id=f"ds-{uuid.uuid4().hex[:12]}",
        name=name.strip() or "Untitled dataset",
        project_id=project_id,
        source=source.strip(),
        rows=rows,
        columns=columns,
        is_demo=False,
    )
    store.save_dataset(record)
    return record


def stub_preview_rows(dataset: DatasetRecord, *, max_rows: int = 5) -> list[dict[str, Any]]:
    """Synthetic preview table from metadata — labeled stub, never reads files."""
    n_cols = max(1, min(dataset.columns or 3, 8))
    n_rows = max(1, min(dataset.rows or 3, max_rows))
    rows: list[dict[str, Any]] = []
    for i in range(n_rows):
        row: dict[str, Any] = {"#": i + 1}
        for c in range(n_cols):
            row[f"col_{c}"] = f"stub-{i}-{c}"
        rows.append(row)
    return rows
