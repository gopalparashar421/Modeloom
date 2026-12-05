"""Schema-driven param form mapping + validation (Plan 004)."""

from __future__ import annotations

import pytest

from modeloom.application.param_forms import (
    UnknownParamTypeError,
    validate_node_params,
    validate_param_value,
    widget_kind_for,
)
from modeloom.domain.catalog import NODE_CATALOG, PARAM_WIDGET_TYPES, ParamSchema


def test_every_catalog_param_maps_to_known_widget() -> None:
    for type_id, node in NODE_CATALOG.items():
        for p in node.params:
            kind = widget_kind_for(p)
            assert kind in PARAM_WIDGET_TYPES, f"{type_id}.{p.name} -> {kind}"


def test_unknown_param_type_fails_loudly() -> None:
    bad = ParamSchema(name="x", param_type="mystery", help="h", api_mapping="a")
    with pytest.raises(UnknownParamTypeError, match="mystery"):
        widget_kind_for(bad)


def test_int_out_of_range_and_enum_invalid() -> None:
    n_est = next(p for p in NODE_CATALOG["train_sklearn"].params if p.name == "n_estimators")
    assert validate_param_value(n_est, 0)  # below minimum
    assert not validate_param_value(n_est, 100)

    est = next(p for p in NODE_CATALOG["train_sklearn"].params if p.name == "estimator")
    assert validate_param_value(est, "NotARealEstimator")
    assert not validate_param_value(est, "RandomForestClassifier")


def test_validate_node_params_aggregates_errors() -> None:
    typedef = NODE_CATALOG["train_sklearn"]
    errors = validate_node_params(
        typedef,
        {"estimator": "nope", "n_estimators": -1, "max_depth": 8},
    )
    assert any("estimator" in e for e in errors)
    assert any("n_estimators" in e for e in errors)
