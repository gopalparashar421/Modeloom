"""Node catalog 3b — frozen starter inventory (Plan 002 Milestone 5).

Widget keys for Plan 004: ``string`` | ``int`` | ``float`` | ``bool`` |
``enum`` | ``path`` | ``code``. Further catalog changes go through Plan 002 owner.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from modeloom.domain.graph import PortType

# Frozen widget inventory (Plan 004 Task 1 consumes this set).
PARAM_WIDGET_TYPES: frozenset[str] = frozenset(
    {"string", "int", "float", "bool", "enum", "path", "code"}
)


class ParamSchema(BaseModel):
    name: str
    param_type: str
    default: Any = None
    minimum: float | None = None
    maximum: float | None = None
    help: str = ""
    api_mapping: str = Field(
        default="",
        description="Anticipated real-library API counterpart",
    )
    choices: list[str] = Field(default_factory=list)


class NodeTypeDef(BaseModel):
    type_id: str
    title: str
    category: str
    compound: bool = False
    inputs: dict[str, PortType] = Field(default_factory=dict)
    outputs: dict[str, PortType] = Field(default_factory=dict)
    params: list[ParamSchema] = Field(default_factory=list)


def _p(
    name: str,
    param_type: str,
    *,
    default: Any = None,
    help: str,
    api_mapping: str,
    minimum: float | None = None,
    maximum: float | None = None,
    choices: list[str] | None = None,
) -> ParamSchema:
    return ParamSchema(
        name=name,
        param_type=param_type,
        default=default,
        help=help,
        api_mapping=api_mapping,
        minimum=minimum,
        maximum=maximum,
        choices=choices or [],
    )


def _node(
    type_id: str,
    title: str,
    category: str,
    *,
    compound: bool = False,
    inputs: dict[str, PortType] | None = None,
    outputs: dict[str, PortType] | None = None,
    params: list[ParamSchema] | None = None,
) -> NodeTypeDef:
    return NodeTypeDef(
        type_id=type_id,
        title=title,
        category=category,
        compound=compound,
        inputs=inputs or {},
        outputs=outputs or {},
        params=params or [],
    )


NODE_CATALOG: dict[str, NodeTypeDef] = {
    # --- shared / Advanced ----------------------------------------------------
    "loop_boundary": _node(
        "loop_boundary",
        "Loop Boundary",
        "Advanced",
        outputs={"mark": PortType.ANY},
        params=[
            _p(
                "loop_kind",
                "enum",
                default="epoch",
                choices=["epoch", "batch", "episode"],
                help="Declares which outer loop this expanded step represents (DD-004).",
                api_mapping="UI-only",
            ),
            _p(
                "label",
                "string",
                default="repeat until done",
                help="Human label shown on the canvas for the loop schematic.",
                api_mapping="UI-only",
            ),
        ],
    ),
    "custom_python": _node(
        "custom_python",
        "Custom Python",
        "Advanced",
        inputs={"in": PortType.ANY},
        outputs={"out": PortType.ANY},
        params=[
            _p(
                "code",
                "code",
                default="# Not executed in v0.1\n",
                help="User code surface; displayed only until a worker executes it.",
                api_mapping="worker subprocess (v0.2+); never UI-process exec",
            ),
        ],
    ),
    "placeholder": _node(
        "placeholder",
        "Placeholder",
        "Advanced",
        inputs={"in": PortType.ANY},
        outputs={"out": PortType.ANY},
        params=[
            _p(
                "note",
                "string",
                default="",
                help="Dev/test stub node retained for session tests.",
                api_mapping="UI-only",
            )
        ],
    ),
    # --- ML / sklearn ---------------------------------------------------------
    "load_sklearn_dataset": _node(
        "load_sklearn_dataset",
        "Load sklearn Dataset",
        "Data",
        outputs={"out": PortType.DATASET},
        params=[
            _p(
                "dataset_name",
                "enum",
                default="iris",
                choices=["iris", "wine", "breast_cancer", "digits"],
                help="Built-in sklearn toy dataset loader.",
                api_mapping="sklearn.datasets.load_<name>",
            ),
        ],
    ),
    "preprocess_sklearn": _node(
        "preprocess_sklearn",
        "Preprocess",
        "ML",
        inputs={"in": PortType.DATASET},
        outputs={"out": PortType.FEATURES},
        params=[
            _p(
                "scaler",
                "enum",
                default="standard",
                choices=["standard", "minmax", "robust", "none"],
                help="Feature scaling strategy before fit.",
                api_mapping="sklearn.preprocessing.StandardScaler | MinMaxScaler | RobustScaler",
            ),
        ],
    ),
    "train_sklearn": _node(
        "train_sklearn",
        "Train (sklearn)",
        "ML",
        compound=True,
        inputs={"in": PortType.FEATURES},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "estimator",
                "enum",
                default="RandomForestClassifier",
                choices=[
                    "RandomForestClassifier",
                    "LogisticRegression",
                    "SVC",
                    "GradientBoostingClassifier",
                ],
                help="Estimator class fitted inside the expanded Train subgraph.",
                api_mapping="sklearn.ensemble / linear_model / svm class name",
            ),
            _p(
                "n_estimators",
                "int",
                default=100,
                minimum=1,
                maximum=2000,
                help="Forest size when estimator is a tree ensemble.",
                api_mapping="RandomForestClassifier(n_estimators=…)",
            ),
            _p(
                "max_depth",
                "int",
                default=None,
                minimum=1,
                maximum=128,
                help="Max tree depth; leave empty for unlimited.",
                api_mapping="RandomForestClassifier(max_depth=…)",
            ),
        ],
    ),
    "fit_estimator": _node(
        "fit_estimator",
        "Fit Estimator",
        "ML",
        inputs={"in": PortType.FEATURES},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "random_state",
                "int",
                default=42,
                help="Seed for reproducible fit.",
                api_mapping="estimator.fit / random_state kwarg",
            ),
        ],
    ),
    "evaluate_sklearn": _node(
        "evaluate_sklearn",
        "Evaluate",
        "ML",
        inputs={"model": PortType.MODEL, "data": PortType.FEATURES},
        outputs={"out": PortType.METRICS},
        params=[
            _p(
                "scoring",
                "enum",
                default="accuracy",
                choices=["accuracy", "f1_macro", "roc_auc", "r2"],
                help="Primary metric reported for the run.",
                api_mapping="sklearn.metrics.get_scorer / score method",
            ),
        ],
    ),
    "save_model_joblib": _node(
        "save_model_joblib",
        "Save Model",
        "ML",
        inputs={"in": PortType.MODEL},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "path",
                "path",
                default="artifacts/model.joblib",
                help="Local path for the serialized estimator.",
                api_mapping="joblib.dump",
            ),
        ],
    ),
    # --- DL / torch -----------------------------------------------------------
    "load_torch_dataset": _node(
        "load_torch_dataset",
        "Load Torch Dataset",
        "Data",
        outputs={"out": PortType.TENSOR},
        params=[
            _p(
                "dataset_name",
                "enum",
                default="MNIST",
                choices=["MNIST", "FashionMNIST", "CIFAR10"],
                help="Torchvision dataset family for the DL starter.",
                api_mapping="torchvision.datasets.<name>",
            ),
            _p(
                "root",
                "path",
                default="./data",
                help="Download / cache directory.",
                api_mapping="torchvision.datasets.*(root=…)",
            ),
        ],
    ),
    "torch_module": _node(
        "torch_module",
        "Build Module",
        "DL",
        inputs={"in": PortType.TENSOR},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "architecture",
                "enum",
                default="mlp",
                choices=["mlp", "small_cnn"],
                help="Starter architecture family (v0.3 executor maps to nn.Module).",
                api_mapping="torch.nn.Sequential / custom Module",
            ),
            _p(
                "hidden_size",
                "int",
                default=128,
                minimum=8,
                maximum=4096,
                help="Hidden width for MLP starter.",
                api_mapping="nn.Linear(in, hidden_size)",
            ),
        ],
    ),
    "train_torch": _node(
        "train_torch",
        "Train (Torch)",
        "DL",
        compound=True,
        inputs={"data": PortType.TENSOR, "model": PortType.MODEL},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "epochs",
                "int",
                default=5,
                minimum=1,
                maximum=1000,
                help="Outer epoch count for the training loop.",
                api_mapping="for epoch in range(epochs)",
            ),
            _p(
                "batch_size",
                "int",
                default=64,
                minimum=1,
                maximum=4096,
                help="Mini-batch size.",
                api_mapping="DataLoader(batch_size=…)",
            ),
            _p(
                "lr",
                "float",
                default=1e-3,
                minimum=1e-6,
                maximum=1.0,
                help="Optimizer learning rate.",
                api_mapping="torch.optim.*(lr=…)",
            ),
            _p(
                "device",
                "enum",
                default="cpu",
                choices=["cpu", "cuda", "mps"],
                help="Training device.",
                api_mapping="torch.device",
            ),
        ],
    ),
    "torch_dataloader_step": _node(
        "torch_dataloader_step",
        "DataLoader Step",
        "DL",
        inputs={"in": PortType.TENSOR},
        outputs={"out": PortType.TENSOR},
        params=[
            _p(
                "shuffle",
                "bool",
                default=True,
                help="Whether each epoch shuffles samples.",
                api_mapping="DataLoader(shuffle=…)",
            ),
        ],
    ),
    "torch_forward": _node(
        "torch_forward",
        "Forward",
        "DL",
        inputs={"model": PortType.MODEL, "batch": PortType.TENSOR},
        outputs={"out": PortType.TENSOR},
        params=[
            _p(
                "train_mode",
                "bool",
                default=True,
                help="Call model.train() vs eval() for this step.",
                api_mapping="nn.Module.train / eval",
            ),
        ],
    ),
    "torch_loss": _node(
        "torch_loss",
        "Loss",
        "DL",
        inputs={"pred": PortType.TENSOR, "batch": PortType.TENSOR},
        outputs={"out": PortType.TENSOR},
        params=[
            _p(
                "loss_fn",
                "enum",
                default="cross_entropy",
                choices=["cross_entropy", "mse", "nll"],
                help="Criterion applied to predictions vs targets.",
                api_mapping="torch.nn.CrossEntropyLoss | MSELoss | NLLLoss",
            ),
        ],
    ),
    "torch_backward": _node(
        "torch_backward",
        "Backward",
        "DL",
        inputs={"loss": PortType.TENSOR},
        outputs={"out": PortType.TENSOR},
        params=[
            _p(
                "retain_graph",
                "bool",
                default=False,
                help="Pass retain_graph to loss.backward().",
                api_mapping="Tensor.backward(retain_graph=…)",
            ),
        ],
    ),
    "torch_optimizer_step": _node(
        "torch_optimizer_step",
        "Optimizer Step",
        "DL",
        inputs={"in": PortType.TENSOR, "model": PortType.MODEL},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "optimizer",
                "enum",
                default="adam",
                choices=["adam", "sgd", "adamw"],
                help="Optimizer class for parameter updates.",
                api_mapping="torch.optim.Adam | SGD | AdamW",
            ),
        ],
    ),
    "evaluate_torch": _node(
        "evaluate_torch",
        "Evaluate (Torch)",
        "DL",
        inputs={"model": PortType.MODEL, "data": PortType.TENSOR},
        outputs={"out": PortType.METRICS},
        params=[
            _p(
                "metric",
                "enum",
                default="accuracy",
                choices=["accuracy", "top5", "loss"],
                help="Metric emitted to the run event stream.",
                api_mapping="torchmetrics / manual eval loop",
            ),
        ],
    ),
    "save_torch_checkpoint": _node(
        "save_torch_checkpoint",
        "Save Checkpoint",
        "DL",
        inputs={"in": PortType.MODEL},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "path",
                "path",
                default="artifacts/model.pt",
                help="Local checkpoint path.",
                api_mapping="torch.save(state_dict, path)",
            ),
        ],
    ),
    # --- RL / torchrl ---------------------------------------------------------
    "gymnasium_env": _node(
        "gymnasium_env",
        "Gymnasium Env",
        "RL",
        outputs={"out": PortType.ENV},
        params=[
            _p(
                "env_id",
                "enum",
                default="CartPole-v1",
                choices=["CartPole-v1", "Pendulum-v1", "MountainCar-v0"],
                help="Gymnasium environment id.",
                api_mapping="gymnasium.make(env_id)",
            ),
        ],
    ),
    "torchrl_agent": _node(
        "torchrl_agent",
        "Agent (TorchRL)",
        "RL",
        compound=True,
        inputs={"env": PortType.ENV},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "frames_per_batch",
                "int",
                default=1000,
                minimum=1,
                maximum=1_000_000,
                help="Collector frames gathered per update.",
                api_mapping="torchrl.collectors SyncCollector(frames_per_batch=…)",
            ),
            _p(
                "total_frames",
                "int",
                default=10_000,
                minimum=1,
                maximum=100_000_000,
                help="Total environment frames for the run.",
                api_mapping="training loop total_frames",
            ),
        ],
    ),
    "env_reset_step": _node(
        "env_reset_step",
        "Env Reset/Step",
        "RL",
        inputs={"env": PortType.ENV},
        outputs={"out": PortType.TRANSITION},
        params=[
            _p(
                "max_steps",
                "int",
                default=500,
                minimum=1,
                maximum=100_000,
                help="Episode step cap before truncate.",
                api_mapping="env.step / TimeLimit",
            ),
        ],
    ),
    "policy_act": _node(
        "policy_act",
        "Policy Act",
        "RL",
        inputs={"in": PortType.TRANSITION},
        outputs={"out": PortType.TRANSITION},
        params=[
            _p(
                "exploration",
                "enum",
                default="eps_greedy",
                choices=["eps_greedy", "greedy", "stochastic"],
                help="Action selection mode during collect.",
                api_mapping="torchrl.modules exploration wrappers",
            ),
        ],
    ),
    "replay_buffer": _node(
        "replay_buffer",
        "Replay Buffer",
        "RL",
        inputs={"in": PortType.TRANSITION},
        outputs={"out": PortType.TRANSITION},
        params=[
            _p(
                "capacity",
                "int",
                default=100_000,
                minimum=1,
                maximum=10_000_000,
                help="Buffer capacity for transitions.",
                api_mapping="torchrl.data.ReplayBuffer",
            ),
        ],
    ),
    "torchrl_update": _node(
        "torchrl_update",
        "Policy Update",
        "RL",
        inputs={"in": PortType.TRANSITION},
        outputs={"out": PortType.MODEL},
        params=[
            _p(
                "algo",
                "enum",
                default="dqn",
                choices=["dqn", "ppo", "sac"],
                help="Update algorithm family (v0.6 executor).",
                api_mapping="torchrl.objectives.*",
            ),
            _p(
                "lr",
                "float",
                default=1e-4,
                minimum=1e-6,
                maximum=1.0,
                help="Optimizer learning rate for the update.",
                api_mapping="torch.optim.*(lr=…)",
            ),
        ],
    ),
    "evaluate_policy": _node(
        "evaluate_policy",
        "Evaluate Policy",
        "RL",
        inputs={"env": PortType.ENV, "policy": PortType.MODEL},
        outputs={"out": PortType.METRICS},
        params=[
            _p(
                "n_episodes",
                "int",
                default=10,
                minimum=1,
                maximum=1000,
                help="Evaluation rollouts after training.",
                api_mapping="gymnasium / torchrl eval loop",
            ),
        ],
    ),
}


def required_starter_type_ids() -> set[str]:
    """Starter-required type ids (excludes test-only ``placeholder``)."""
    return set(NODE_CATALOG) - {"placeholder"}


# Back-compat alias — Studio/session code may still import the old name.
STUB_CATALOG = NODE_CATALOG
