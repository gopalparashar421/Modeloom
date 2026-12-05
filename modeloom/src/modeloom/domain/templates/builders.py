"""Graph builders for the three starters (discipline-honest drawings)."""

from __future__ import annotations

from modeloom.domain.catalog import NODE_CATALOG, NodeTypeDef
from modeloom.domain.graph import GraphDocument, GraphNode, connect


def _add_from_catalog(
    graph: GraphDocument,
    *,
    node_id: str,
    type_id: str,
    x: float,
    y: float,
    title: str | None = None,
    params: dict | None = None,
) -> GraphNode:
    typedef: NodeTypeDef = NODE_CATALOG[type_id]
    node = graph.add_node(
        id=node_id,
        type_id=typedef.type_id,
        title=title or typedef.title,
        inputs=dict(typedef.inputs),
        outputs=dict(typedef.outputs),
        compound=typedef.compound,
        subgraph_id=f"sg-{node_id}" if typedef.compound else None,
        params={p.name: p.default for p in typedef.params} | (params or {}),
    )
    node.x = x
    node.y = y
    return node


def build_sklearn_template() -> GraphDocument:
    """ML: Load → Preprocess → Train (compound) → Evaluate → Save."""
    root = GraphDocument(id="tmpl-sklearn-iris", name="sklearn — Iris")
    _add_from_catalog(
        root,
        node_id="load",
        type_id="load_sklearn_dataset",
        x=40,
        y=100,
        params={"dataset_name": "iris"},
    )
    _add_from_catalog(
        root,
        node_id="prep",
        type_id="preprocess_sklearn",
        x=220,
        y=100,
        params={"scaler": "standard"},
    )
    train = _add_from_catalog(
        root,
        node_id="train",
        type_id="train_sklearn",
        x=400,
        y=100,
        params={
            "estimator": "RandomForestClassifier",
            "n_estimators": 100,
            "max_depth": None,
        },
    )
    _add_from_catalog(
        root,
        node_id="eval",
        type_id="evaluate_sklearn",
        x=580,
        y=100,
        params={"scoring": "accuracy"},
    )
    _add_from_catalog(
        root,
        node_id="save",
        type_id="save_model_joblib",
        x=760,
        y=100,
        params={"path": "artifacts/model.joblib"},
    )
    connect(root, "load", "out", "prep", "in")
    connect(root, "prep", "out", "train", "in")
    connect(root, "train", "out", "eval", "model")
    connect(root, "prep", "out", "eval", "data")
    connect(root, "train", "out", "save", "in")

    inner = GraphDocument(id=train.subgraph_id or "sg-train", name="Train", parent_id=root.id)
    _add_from_catalog(
        inner,
        node_id="fit",
        type_id="fit_estimator",
        x=120,
        y=80,
        params={"random_state": 42},
    )
    root.subgraphs[inner.id] = inner
    return root


def build_torch_template() -> GraphDocument:
    """DL: data/module/train/eval/save; Train expand = one-iteration DAG + loop_boundary."""
    root = GraphDocument(id="tmpl-torch-mnist", name="PyTorch — MNIST")
    _add_from_catalog(
        root,
        node_id="load",
        type_id="load_torch_dataset",
        x=40,
        y=100,
        params={"dataset_name": "MNIST", "root": "./data"},
    )
    _add_from_catalog(
        root,
        node_id="module",
        type_id="torch_module",
        x=220,
        y=100,
        params={"architecture": "mlp", "hidden_size": 128},
    )
    train = _add_from_catalog(
        root,
        node_id="train",
        type_id="train_torch",
        x=400,
        y=100,
        params={"epochs": 5, "batch_size": 64, "lr": 1e-3, "device": "cpu"},
    )
    _add_from_catalog(
        root,
        node_id="eval",
        type_id="evaluate_torch",
        x=580,
        y=100,
        params={"metric": "accuracy"},
    )
    _add_from_catalog(
        root,
        node_id="save",
        type_id="save_torch_checkpoint",
        x=760,
        y=100,
        params={"path": "artifacts/model.pt"},
    )
    connect(root, "load", "out", "module", "in")
    connect(root, "load", "out", "train", "data")
    connect(root, "module", "out", "train", "model")
    connect(root, "train", "out", "eval", "model")
    connect(root, "load", "out", "eval", "data")
    connect(root, "train", "out", "save", "in")

    inner = GraphDocument(id=train.subgraph_id or "sg-train", name="Train", parent_id=root.id)
    _add_from_catalog(
        inner,
        node_id="loop",
        type_id="loop_boundary",
        x=40,
        y=40,
        params={"loop_kind": "epoch", "label": "for each epoch x batch"},
    )
    _add_from_catalog(
        inner,
        node_id="batch",
        type_id="torch_dataloader_step",
        x=40,
        y=140,
        params={"shuffle": True},
    )
    _add_from_catalog(
        inner,
        node_id="fwd",
        type_id="torch_forward",
        x=240,
        y=140,
        params={"train_mode": True},
    )
    _add_from_catalog(
        inner,
        node_id="loss",
        type_id="torch_loss",
        x=440,
        y=140,
        params={"loss_fn": "cross_entropy"},
    )
    _add_from_catalog(
        inner,
        node_id="bwd",
        type_id="torch_backward",
        x=640,
        y=140,
        params={"retain_graph": False},
    )
    _add_from_catalog(
        inner,
        node_id="opt",
        type_id="torch_optimizer_step",
        x=840,
        y=140,
        params={"optimizer": "adam"},
    )
    # Schematic: loop mark is not wired into the compute path (UI-only cue).
    connect(inner, "batch", "out", "fwd", "batch")
    connect(inner, "fwd", "out", "loss", "pred")
    connect(inner, "batch", "out", "loss", "batch")
    connect(inner, "loss", "out", "bwd", "loss")
    connect(inner, "bwd", "out", "opt", "in")
    root.subgraphs[inner.id] = inner
    return root


def build_torchrl_template() -> GraphDocument:
    """RL: env → agent → evaluate; Agent expand = unrolled episode step (DAG)."""
    root = GraphDocument(id="tmpl-torchrl-cartpole", name="TorchRL — CartPole")
    _add_from_catalog(
        root,
        node_id="env",
        type_id="gymnasium_env",
        x=80,
        y=120,
        params={"env_id": "CartPole-v1"},
    )
    agent = _add_from_catalog(
        root,
        node_id="agent",
        type_id="torchrl_agent",
        x=300,
        y=120,
        params={"frames_per_batch": 1000, "total_frames": 10_000},
    )
    _add_from_catalog(
        root,
        node_id="eval",
        type_id="evaluate_policy",
        x=520,
        y=120,
        params={"n_episodes": 10},
    )
    connect(root, "env", "out", "agent", "env")
    connect(root, "env", "out", "eval", "env")
    connect(root, "agent", "out", "eval", "policy")

    inner = GraphDocument(id=agent.subgraph_id or "sg-agent", name="Agent", parent_id=root.id)
    _add_from_catalog(
        inner,
        node_id="loop",
        type_id="loop_boundary",
        x=40,
        y=40,
        params={"loop_kind": "episode", "label": "env ↔ agent rollout cycle"},
    )
    _add_from_catalog(
        inner,
        node_id="step",
        type_id="env_reset_step",
        x=40,
        y=140,
        params={"max_steps": 500},
    )
    _add_from_catalog(
        inner,
        node_id="act",
        type_id="policy_act",
        x=240,
        y=140,
        params={"exploration": "eps_greedy"},
    )
    _add_from_catalog(
        inner,
        node_id="buf",
        type_id="replay_buffer",
        x=440,
        y=140,
        params={"capacity": 100_000},
    )
    _add_from_catalog(
        inner,
        node_id="upd",
        type_id="torchrl_update",
        x=640,
        y=140,
        params={"algo": "dqn", "lr": 1e-4},
    )
    connect(inner, "step", "out", "act", "in")
    connect(inner, "act", "out", "buf", "in")
    connect(inner, "buf", "out", "upd", "in")
    root.subgraphs[inner.id] = inner
    return root
