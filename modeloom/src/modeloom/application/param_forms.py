"""Map catalog ParamSchema -> widget kinds and validate values (Plan 004)."""

from __future__ import annotations

from typing import Any

from modeloom.domain.catalog import PARAM_WIDGET_TYPES, NodeTypeDef, ParamSchema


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
    """Return human-readable error strings (empty = valid)."""
    widget_kind_for(param)  # loud unknown
    errors: list[str] = []
    name = param.name

    if param.param_type == "int":
        if value is None:
            return errors  # optional ints (e.g. max_depth)
        if not isinstance(value, int) or isinstance(value, bool):
            errors.append(f"{name}: expected int")
            return errors
        if param.minimum is not None and value < param.minimum:
            errors.append(f"{name}: must be >= {param.minimum}")
        if param.maximum is not None and value > param.maximum:
            errors.append(f"{name}: must be <= {param.maximum}")
    elif param.param_type == "float":
        if value is None:
            return errors
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(f"{name}: expected float")
            return errors
        num = float(value)
        if param.minimum is not None and num < param.minimum:
            errors.append(f"{name}: must be >= {param.minimum}")
        if param.maximum is not None and num > param.maximum:
            errors.append(f"{name}: must be <= {param.maximum}")
    elif param.param_type == "bool":
        if not isinstance(value, bool):
            errors.append(f"{name}: expected bool")
    elif param.param_type == "enum":
        if value not in param.choices:
            errors.append(f"{name}: must be one of {param.choices}")
    elif (
        param.param_type in {"string", "path", "code"}
        and value is not None
        and not isinstance(value, str)
    ):
        errors.append(f"{name}: expected string")
    return errors


def validate_node_params(typedef: NodeTypeDef, params: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    by_name = {p.name: p for p in typedef.params}
    for name, schema in by_name.items():
        if name in params:
            errors.extend(validate_param_value(schema, params[name]))
    return errors
