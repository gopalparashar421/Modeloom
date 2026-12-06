"""Light deployments list from frozen seed ID (Plan 006 M4)."""

from __future__ import annotations

from modeloom.application.deployments import list_deployments
from modeloom.infrastructure.persistence.seed import DEMO_DEPLOYMENT_ID


def test_list_deployments_includes_demo_id() -> None:
    cards = list_deployments()
    assert len(cards) >= 1
    demo = next(c for c in cards if c.id == DEMO_DEPLOYMENT_ID)
    assert demo.status
    assert demo.endpoint
    assert "v0.5" in demo.framing.lower() or "v0.5" in demo.framing
    # No pretend-live toggle fields required — honesty via framing
    assert not getattr(demo, "live", False)
