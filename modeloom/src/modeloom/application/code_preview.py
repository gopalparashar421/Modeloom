"""Hand-written View Python snippets keyed by template + graph level.

Lookup contract consumed by the inspector (Plan 004); content authored in
Plan 005 Tasks 2-5 to match each starter's graph levels.
"""

from __future__ import annotations

_SNIPPETS: dict[tuple[str, str], str] = {
    (
        "tmpl-sklearn-iris",
        "Pipeline",
    ): """\
# sklearn starter — pipeline level (v0.1 preview; not executed)
from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

X, y = load_iris(return_X_y=True)
X = StandardScaler().fit_transform(X)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)
print("accuracy", accuracy_score(y, model.predict(X)))
joblib.dump(model, "artifacts/model.joblib")
""",
    (
        "tmpl-sklearn-iris",
        "Train",
    ): """\
# sklearn starter — expanded Train (fit_estimator step)
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
""",
    (
        "tmpl-torch-mnist",
        "Pipeline",
    ): """\
# PyTorch starter — pipeline level (v0.1 preview; not executed)
import torch
from torchvision import datasets, transforms

ds = datasets.MNIST("./data", train=True, download=True, transform=transforms.ToTensor())
model = torch.nn.Sequential(
    torch.nn.Flatten(),
    torch.nn.Linear(28 * 28, 128),
    torch.nn.ReLU(),
    torch.nn.Linear(128, 10),
)
# see Train level for the epoch loop (DD-004 one-iteration schematic)
""",
    (
        "tmpl-torch-mnist",
        "Train",
    ): """\
# PyTorch starter — expanded Train (one-iteration DAG; epochs wrap this)
for epoch in range(epochs):
    for batch, target in dataloader:
        optimizer.zero_grad()
        pred = model(batch)
        loss = criterion(pred, target)
        loss.backward()
        optimizer.step()
""",
    (
        "tmpl-torchrl-cartpole",
        "Pipeline",
    ): """\
# TorchRL starter — pipeline level (v0.1 preview; not executed)
import gymnasium as gym

env = gym.make("CartPole-v1")
# Agent compound collects + updates; see Agent level for the rollout step
""",
    (
        "tmpl-torchrl-cartpole",
        "Agent",
    ): """\
# TorchRL starter — expanded Agent (one episode step; loop_boundary=episode)
obs, info = env.reset()
# for each episode:
#   act = policy(obs)
#   transition = env.step(act)
#   buffer.add(transition)
#   policy = update(buffer.sample())
""",
}


def preview_python(
    template_id: str,
    *,
    level: str,
    at_root: bool = False,
) -> str:
    """Return snippet for ``template_id``.

    ``at_root=True`` selects the pipeline-level snippet regardless of the
    display name of the root graph (e.g. "sklearn — Iris").
    """
    level_key = "Pipeline" if at_root else level
    key = (template_id, level_key)
    if key in _SNIPPETS:
        return _SNIPPETS[key]
    pipe = (template_id, "Pipeline")
    if pipe in _SNIPPETS and level_key != "Pipeline":
        # Unknown inner name on a known template — fall back to pipeline text.
        return _SNIPPETS[pipe]
    return (
        f"# Python preview not available for template={template_id!r} level={level!r}\n"
        "# Stub until Plan 005 authors the hand-written snippet.\n"
    )
