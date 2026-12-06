"""Plan 007 M1 — run simulator + failure-mode gates (TDD)."""

from __future__ import annotations

import pytest

from modeloom.domain.catalog import NODE_CATALOG
from modeloom.domain.graph import GraphDocument, GraphEdge, PortType
from modeloom.domain.runs import RunEventKind, RunStatus
from modeloom.domain.templates.registry import load_template_graph
from modeloom.infrastructure.persistence.memory import InMemoryPersistence
from modeloom.infrastructure.persistence.models import ProjectRecord
from modeloom.infrastructure.persistence.unavailable import UnavailablePersistence


def _minimal_valid_graph() -> GraphDocument:
    return load_template_graph("tmpl-sklearn-iris")


def test_happy_path_emits_lifecycle_and_persists() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph, is_demo=False))
    result = simulate_run(
        store,
        project_id="proj-1",
        graph=graph,
        name="sim-ok",
    )
    assert result.status is RunStatus.SUCCEEDED
    assert result.run_id
    kinds = [e.kind for e in result.events]
    assert RunEventKind.STATE in kinds
    assert RunEventKind.LOG in kinds
    assert RunEventKind.PROGRESS in kinds
    assert RunEventKind.METRIC in kinds
    assert all(e.run_id == result.run_id for e in result.events)
    statuses = [e.status for e in result.events if e.kind is RunEventKind.STATE]
    assert statuses[0] is RunStatus.QUEUED
    assert RunStatus.RUNNING in statuses
    assert statuses[-1] is RunStatus.SUCCEEDED
    saved = store.list_runs("proj-1")
    assert any(r.id == result.run_id and r.status is RunStatus.SUCCEEDED for r in saved)
    assert result.metrics


def test_cancel_mid_run_yields_cancelled() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    cancel_at = {"n": 0}

    def should_cancel() -> bool:
        cancel_at["n"] += 1
        return cancel_at["n"] >= 3

    result = simulate_run(
        store,
        project_id="proj-1",
        graph=graph,
        name="sim-cancel",
        should_cancel=should_cancel,
    )
    assert result.status is RunStatus.CANCELLED
    statuses = [e.status for e in result.events if e.kind is RunEventKind.STATE]
    assert RunStatus.RUNNING in statuses
    assert statuses[-1] is RunStatus.CANCELLED
    # Mid-run: at least one root node finished before cancel (not immediate abort).
    assert any(s == "succeeded" for s in result.node_statuses.values())
    assert any(s == "cancelled" for s in result.node_statuses.values())
    saved = next(r for r in store.list_runs("proj-1") if r.id == result.run_id)
    assert saved.status is RunStatus.CANCELLED


def test_stub_fault_yields_failed_stub_service_error() -> None:
    from modeloom.application.run_simulator import StubServiceError, simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(
        store,
        project_id="proj-1",
        graph=graph,
        name="sim-fault",
        inject_stub_fault=True,
    )
    assert result.status is RunStatus.FAILED
    assert result.error_type is StubServiceError
    assert any(e.kind is RunEventKind.STATE and e.status is RunStatus.FAILED for e in result.events)


@pytest.mark.parametrize(
    "mutate,match",
    [
        pytest.param(
            lambda g: (
                setattr(
                    g,
                    "subgraphs",
                    {
                        "a": GraphDocument(
                            id="a",
                            name="a",
                            subgraphs={
                                "b": GraphDocument(
                                    id="b",
                                    name="b",
                                    subgraphs={"c": GraphDocument(id="c", name="c")},
                                )
                            },
                        )
                    },
                ),
                g,
            )[1],
            "depth",
            id="FM-01-depth",
        ),
        pytest.param(
            lambda g: (
                g.edges.append(
                    GraphEdge(
                        id="cycle",
                        source_node=next(iter(g.nodes)),
                        source_port=next(iter(next(iter(g.nodes.values())).outputs)),
                        target_node=next(iter(g.nodes)),
                        target_port=next(iter(next(iter(g.nodes.values())).inputs or {"x": None})),
                    )
                )
                if False
                else _force_cycle(g),
                g,
            )[1],
            "cycle",
            id="FM-02-cycle",
        ),
    ],
)
def test_gate_depth_and_cycle(mutate, match: str) -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    mutate(graph)
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert match in (result.message or "").lower()
    assert not any(e.status is RunStatus.RUNNING for e in result.events)


def _force_cycle(g: GraphDocument) -> GraphDocument:
    """Bypass connect() to plant a cycle for validate()."""
    nodes = list(g.nodes.values())
    a, b = nodes[0], nodes[1]
    src_port = next(iter(a.outputs))
    # Prefer a real input on b; else add a temporary compatible input.
    if b.inputs:
        tgt_port = next(iter(b.inputs))
    else:
        tgt_port = "in"
        b.inputs[tgt_port] = a.outputs[src_port]
    g.edges.append(
        GraphEdge(
            id="planted-ab",
            source_node=a.id,
            source_port=src_port,
            target_node=b.id,
            target_port=tgt_port,
        )
    )
    src_port_b = next(iter(b.outputs)) if b.outputs else None
    if src_port_b is None:
        b.outputs["out"] = PortType.ANY
        src_port_b = "out"
    if a.inputs:
        tgt_a = next(iter(a.inputs))
    else:
        tgt_a = "in"
        a.inputs[tgt_a] = PortType.ANY
    g.edges.append(
        GraphEdge(
            id="planted-ba",
            source_node=b.id,
            source_port=src_port_b,
            target_node=a.id,
            target_port=tgt_a,
        )
    )
    return g


def test_gate_missing_edge_node() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    n = next(iter(graph.nodes.values()))
    sport = next(iter(n.outputs))
    graph.edges.append(
        GraphEdge(
            id="bad-edge",
            source_node=n.id,
            source_port=sport,
            target_node="missing-node",
            target_port="in",
        )
    )
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "missing node" in (result.message or "")


def test_gate_missing_source_port() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    nodes = list(graph.nodes.values())
    a, b = nodes[0], nodes[1]
    tport = next(iter(b.inputs)) if b.inputs else "x"
    if not b.inputs:
        b.inputs["x"] = PortType.ANY
        tport = "x"
    graph.edges.append(
        GraphEdge(
            id="bad-src",
            source_node=a.id,
            source_port="no_such_port",
            target_node=b.id,
            target_port=tport,
        )
    )
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "missing source port" in (result.message or "")


def test_gate_missing_target_port() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    nodes = list(graph.nodes.values())
    a, b = nodes[0], nodes[1]
    sport = next(iter(a.outputs))
    graph.edges.append(
        GraphEdge(
            id="bad-tgt",
            source_node=a.id,
            source_port=sport,
            target_node=b.id,
            target_port="no_such_port",
        )
    )
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "missing target port" in (result.message or "")


def test_gate_incompatible_ports() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    # Plant incompatible edge types without connect()
    nodes = list(graph.nodes.values())
    a, b = nodes[0], nodes[1]
    sport = next(iter(a.outputs))
    a.outputs[sport] = PortType.TENSOR
    if b.inputs:
        tport = next(iter(b.inputs))
    else:
        tport = "in"
        b.inputs[tport] = PortType.DATASET
    b.inputs[tport] = PortType.DATASET
    graph.edges.append(
        GraphEdge(
            id="incompat",
            source_node=a.id,
            source_port=sport,
            target_node=b.id,
            target_port=tport,
        )
    )
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "incompatible" in (result.message or "")


def test_gate_unknown_type_id() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    nid = next(iter(graph.nodes))
    graph.nodes[nid].type_id = "not-a-real-type"
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "unknown type_id" in (result.message or "")


def test_gate_compound_flag_mismatch() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    for node in graph.nodes.values():
        typedef = NODE_CATALOG[node.type_id]
        if not typedef.compound:
            node.compound = True
            break
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "compound flag mismatch" in (result.message or "")


def test_gate_unknown_input_port() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    node = next(n for n in graph.nodes.values() if NODE_CATALOG[n.type_id].inputs)
    node.inputs["__bogus_in__"] = PortType.ANY
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "unknown input port" in (result.message or "")


def test_gate_input_port_type_mismatch() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    graph.edges.clear()  # avoid edge-port checks masking catalog mismatch
    node = next(n for n in graph.nodes.values() if NODE_CATALOG[n.type_id].inputs)
    port = next(iter(NODE_CATALOG[node.type_id].inputs))
    catalog_t = NODE_CATALOG[node.type_id].inputs[port]
    node.inputs[port] = PortType.TENSOR if catalog_t is not PortType.TENSOR else PortType.DATASET
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "input" in (result.message or "") and "!=" in (result.message or "")


def test_gate_unknown_output_port() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    node = next(n for n in graph.nodes.values() if NODE_CATALOG[n.type_id].outputs)
    node.outputs["__bogus_out__"] = PortType.ANY
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "unknown output port" in (result.message or "")


def test_gate_output_port_type_mismatch() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    graph.edges.clear()
    node = next(n for n in graph.nodes.values() if NODE_CATALOG[n.type_id].outputs)
    port = next(iter(NODE_CATALOG[node.type_id].outputs))
    catalog_t = NODE_CATALOG[node.type_id].outputs[port]
    node.outputs[port] = PortType.TENSOR if catalog_t is not PortType.TENSOR else PortType.DATASET
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "output" in (result.message or "") and "!=" in (result.message or "")


def test_gate_unknown_param() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    node = next(iter(graph.nodes.values()))
    node.params["__not_a_param__"] = 1
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "unknown param" in (result.message or "")


def test_gate_invalid_param_type() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    # Find a node with an int param
    for node in graph.nodes.values():
        for p in NODE_CATALOG[node.type_id].params:
            if p.param_type == "int":
                node.params[p.name] = "not-an-int"
                store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
                result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
                assert result.status is RunStatus.FAILED
                assert "expected int" in (result.message or "")
                return
    pytest.fail("no int param found in template")


def test_gate_invalid_param_range() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    for node in graph.nodes.values():
        for p in NODE_CATALOG[node.type_id].params:
            if p.param_type == "int" and p.minimum is not None:
                node.params[p.name] = int(p.minimum) - 1
                store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
                result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
                assert result.status is RunStatus.FAILED
                assert "must be >=" in (result.message or "")
                return
    pytest.fail("no ranged int param found")


def test_gate_invalid_enum_choice() -> None:
    from modeloom.application.run_simulator import simulate_run

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    for node in graph.nodes.values():
        for p in NODE_CATALOG[node.type_id].params:
            if p.param_type == "enum" and p.choices:
                node.params[p.name] = "__not_in_choices__"
                store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
                result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
                assert result.status is RunStatus.FAILED
                assert "must be one of" in (result.message or "")
                return
    pytest.fail("no enum param found")


def test_gate_unknown_param_type_in_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    from modeloom.application.run_simulator import simulate_run
    from modeloom.domain import catalog_validate as cv

    store = InMemoryPersistence()
    graph = _minimal_valid_graph()
    node = next(n for n in graph.nodes.values() if NODE_CATALOG[n.type_id].params)
    param = NODE_CATALOG[node.type_id].params[0]
    node.params[param.name] = param.default

    real = cv.validate_param_value

    def boom(p, value):
        if p.name == param.name:
            return [f"{p.name}: unknown param_type 'nope'"]
        return real(p, value)

    monkeypatch.setattr(cv, "validate_param_value", boom)
    store.save_project(ProjectRecord(id="proj-1", name="t", graph=graph))
    result = simulate_run(store, project_id="proj-1", graph=graph, name="gate")
    assert result.status is RunStatus.FAILED
    assert "unknown param_type" in (result.message or "")


def test_unavailable_persist_surfaces_persistence_error() -> None:
    from modeloom.application.run_simulator import simulate_run
    from modeloom.infrastructure.persistence.errors import PersistenceError

    graph = _minimal_valid_graph()
    store = UnavailablePersistence()
    with pytest.raises(PersistenceError):
        simulate_run(store, project_id="proj-1", graph=graph, name="no-store")
