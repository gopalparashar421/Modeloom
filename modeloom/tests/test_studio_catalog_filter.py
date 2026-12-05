"""Node library search over catalog (Plan 003 Task 2)."""

from __future__ import annotations

from modeloom.domain.catalog import NODE_CATALOG, NodeTypeDef
from modeloom.domain.graph import PortType
from modeloom.presentation.studio.library import filter_catalog


def test_filter_catalog_empty_query_returns_all() -> None:
    assert len(filter_catalog(NODE_CATALOG, "")) == len(NODE_CATALOG)


def test_filter_catalog_matches_title_and_category_case_insensitive() -> None:
    catalog = {
        "a": NodeTypeDef(
            type_id="a",
            title="Load Data",
            category="Data",
            outputs={"out": PortType.DATASET},
        ),
        "b": NodeTypeDef(
            type_id="b",
            title="Train Model",
            category="ML",
            inputs={"in": PortType.DATASET},
        ),
    }
    hits = filter_catalog(catalog, "load")
    assert [n.type_id for n in hits] == ["a"]
    hits2 = filter_catalog(catalog, "ml")
    assert [n.type_id for n in hits2] == ["b"]
