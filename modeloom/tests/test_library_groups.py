"""Categorized node library (Plan 011 Phase A)."""

from __future__ import annotations

from modeloom.domain.catalog import NODE_CATALOG, NodeTypeDef
from modeloom.domain.graph import PortType
from modeloom.presentation.studio.library import filter_catalog, group_catalog_by_category


def test_group_catalog_by_category_orders_categories_and_titles() -> None:
    catalog = {
        "b": NodeTypeDef(
            type_id="b",
            title="Beta",
            category="ML",
            inputs={"in": PortType.DATASET},
        ),
        "a": NodeTypeDef(
            type_id="a",
            title="Alpha",
            category="Data",
            outputs={"out": PortType.DATASET},
        ),
        "c": NodeTypeDef(
            type_id="c",
            title="Charlie",
            category="ML",
            inputs={"in": PortType.DATASET},
        ),
    }
    groups = group_catalog_by_category(list(catalog.values()))
    assert [name for name, _ in groups] == ["Data", "ML"]
    assert [n.type_id for n in groups[0][1]] == ["a"]
    assert [n.type_id for n in groups[1][1]] == ["b", "c"]


def test_filter_then_group_preserves_search_hits() -> None:
    hits = filter_catalog(NODE_CATALOG, "train")
    groups = group_catalog_by_category(hits)
    flat = [n.type_id for _, nodes in groups for n in nodes]
    assert set(flat) == {n.type_id for n in hits}
    assert groups
    assert all(nodes for _, nodes in groups)
