"""Validate graph documents against the frozen node catalog."""

from __future__ import annotations

from typing import Any

from modeloom.domain.catalog import PARAM_WIDGET_TYPES, NodeTypeDef, ParamSchema
from modeloom.domain.graph import GraphDocument, GraphValidationError


def validate_param_value(param: ParamSchema, value: Any) -> list[str]:
    """Return human-readable error strings (empty = valid)."""
    errors: list[str] = []
    name = param.name
    if param.param_type not in PARAM_WIDGET_TYPES:
        return [f"{name}: unknown param_type {param.param_type!r}"]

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


def validate_graph_against_catalog(
    graph: GraphDocument,
    catalog: dict[str, NodeTypeDef],
) -> None:
    """Raise GraphValidationError if any node/param/port drifts from catalog."""
    _validate_level(graph, catalog)
    for sg in graph.subgraphs.values():
        validate_graph_against_catalog(sg, catalog)


def _validate_level(graph: GraphDocument, catalog: dict[str, NodeTypeDef]) -> None:
    for node in graph.nodes.values():
        if node.type_id not in catalog:
            raise GraphValidationError(f"unknown type_id {node.type_id!r}")
        typedef = catalog[node.type_id]
        if node.compound != typedef.compound:
            raise GraphValidationError(f"{node.id}: compound flag mismatch for {node.type_id}")
        for port, ptype in node.inputs.items():
            if port not in typedef.inputs:
                raise GraphValidationError(f"{node.id}: unknown input port {port}")
            if ptype != typedef.inputs[port]:
                raise GraphValidationError(
                    f"{node.id}: input {port} type {ptype} != catalog {typedef.inputs[port]}"
                )
        for port, ptype in node.outputs.items():
            if port not in typedef.outputs:
                raise GraphValidationError(f"{node.id}: unknown output port {port}")
            if ptype != typedef.outputs[port]:
                raise GraphValidationError(
                    f"{node.id}: output {port} type {ptype} != catalog {typedef.outputs[port]}"
                )
        allowed = {p.name for p in typedef.params}
        for key in node.params:
            if key not in allowed:
                raise GraphValidationError(f"{node.id}: unknown param {key}")
        value_errors = validate_node_params(typedef, node.params)
        if value_errors:
            raise GraphValidationError(f"{node.id}: " + "; ".join(value_errors))
