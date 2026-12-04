"""Backend health model — Redis + Postgres required (ADR-007 / ADR-014)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel


class BackendStatus(StrEnum):
    STARTING = "starting"
    READY = "ready"
    UNHEALTHY = "unhealthy"


class BackendHealth(BaseModel):
    status: BackendStatus = BackendStatus.STARTING
    postgres_ok: bool = False
    redis_ok: bool = False
    detail: str = "Checking backend…"

    def refresh_from_flags(self, *, postgres_ok: bool, redis_ok: bool) -> None:
        self.postgres_ok = postgres_ok
        self.redis_ok = redis_ok
        if postgres_ok and redis_ok:
            self.status = BackendStatus.READY
            self.detail = "Backend ready"
        else:
            self.status = BackendStatus.UNHEALTHY
            missing = []
            if not postgres_ok:
                missing.append("Postgres")
            if not redis_ok:
                missing.append("Redis")
            self.detail = (
                f"Unhealthy: {', '.join(missing)} — run `docker compose up -d` from the repo root"
            )
