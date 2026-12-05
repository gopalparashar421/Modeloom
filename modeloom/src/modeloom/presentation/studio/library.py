"""Node library search + category grouping (catalog-driven)."""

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


def group_catalog_by_category(
    nodes: list[NodeTypeDef],
) -> list[tuple[str, list[NodeTypeDef]]]:
    """Group filtered nodes by category (sorted category, then title)."""
    buckets: dict[str, list[NodeTypeDef]] = {}
    for node in nodes:
        buckets.setdefault(node.category, []).append(node)
    groups: list[tuple[str, list[NodeTypeDef]]] = []
    for category in sorted(buckets):
        ordered = sorted(buckets[category], key=lambda n: n.title.lower())
        groups.append((category, ordered))
    return groups
