"""Light deployments list keyed on frozen seed ID (Plan 006 M4)."""

from __future__ import annotations

from dataclasses import dataclass

from modeloom.infrastructure.persistence.seed import DEMO_DEPLOYMENT_ID, DEMO_MODEL_ID


@dataclass(frozen=True, slots=True)
class DeploymentCard:
    id: str
    name: str
    status: str
    endpoint: str
    model_id: str
    framing: str


def list_deployments() -> list[DeploymentCard]:
    """Documented seed cards — no serving API, no live toggles."""
    return [
        DeploymentCard(
            id=DEMO_DEPLOYMENT_ID,
            name="Local Iris endpoint (demo)",
            status="planned",
            endpoint="http://localhost:8080/predict  (placeholder)",
            model_id=DEMO_MODEL_ID,
            framing="Execution arrives in v0.5 — this card is seed UI only.",
        )
    ]
