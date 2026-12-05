"""Node library search helpers (catalog-driven)."""

from __future__ import annotations

from modeloom.domain.catalog import NodeTypeDef


def filter_catalog(
    catalog: dict[str, NodeTypeDef],
    query: str,
) -> list[NodeTypeDef]:
    q = query.strip().lower()
    items = list(catalog.values())
    if not q:
        return items
    return [
        n
        for n in items
        if q in n.title.lower() or q in n.category.lower() or q in n.type_id.lower()
    ]
