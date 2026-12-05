"""Map catalog ParamSchema -> widget kinds and validate values (Plan 004)."""

from __future__ import annotations

from typing import Any

from modeloom.domain.catalog import PARAM_WIDGET_TYPES, ParamSchema
from modeloom.domain.catalog_validate import validate_node_params
from modeloom.domain.catalog_validate import (
    validate_param_value as _domain_validate_param_value,
)


class UnknownParamTypeError(ValueError):
    """Catalog param_type is not in the frozen widget inventory."""


def widget_kind_for(param: ParamSchema) -> str:
    """Return the frozen widget key for ``param``; never silently ignore unknowns."""
    if param.param_type not in PARAM_WIDGET_TYPES:
        raise UnknownParamTypeError(
            f"unknown param_type {param.param_type!r} for {param.name!r}; "
            f"expected one of {sorted(PARAM_WIDGET_TYPES)}"
        )
    return param.param_type


def validate_param_value(param: ParamSchema, value: Any) -> list[str]:
    """Return human-readable error strings (empty = valid).

    Form path: unknown ``param_type`` raises ``UnknownParamTypeError``.
    """
    widget_kind_for(param)
    return _domain_validate_param_value(param, value)


__all__ = [
    "UnknownParamTypeError",
    "validate_node_params",
    "validate_param_value",
    "widget_kind_for",
]
