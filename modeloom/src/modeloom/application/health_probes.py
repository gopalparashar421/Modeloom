"""Live probes for Postgres + Redis (compose stack)."""

from __future__ import annotations

import logging
import os

from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlmodel import Session

from modeloom.application.backend_health import BackendHealth
from modeloom.infrastructure.persistence.engine import make_engine

logger = logging.getLogger("modeloom.health")

_probe_engine: Engine | None = None
_probe_dsn: str | None = None


def reset_postgres_probe_engine() -> None:
    """Drop the cached probe engine (tests / URL change)."""
    global _probe_engine, _probe_dsn
    if _probe_engine is not None:
        _probe_engine.dispose()
    _probe_engine = None
    _probe_dsn = None


def _postgres_probe_engine(dsn: str) -> Engine:
    """Reuse one engine across probes; rebuild when DATABASE_URL changes."""
    global _probe_engine, _probe_dsn
    if _probe_engine is not None and _probe_dsn == dsn:
        return _probe_engine
    if _probe_engine is not None:
        _probe_engine.dispose()
    _probe_engine = make_engine(dsn, connect_timeout=3)
    _probe_dsn = dsn
    return _probe_engine


def probe_postgres() -> bool:
    """Sync SQLModel probe — safe to call from Flet's running asyncio loop."""
    dsn = os.environ.get("DATABASE_URL", "").strip()
    if not dsn:
        return False
    try:
        engine = _postgres_probe_engine(dsn)
        with Session(engine) as session:
            session.exec(text("SELECT 1"))
        return True
    except Exception:
        logger.debug("Postgres probe failed", exc_info=True)
        return False


def probe_redis() -> bool:
    url = os.environ.get("REDIS_URL", "").strip()
    if not url:
        return False
    try:
        import redis

        client = redis.Redis.from_url(url, socket_connect_timeout=2)
        return bool(client.ping())
    except Exception:
        logger.debug("Redis probe failed", exc_info=True)
        return False


def refresh_backend_health(health: BackendHealth | None = None) -> BackendHealth:
    health = health or BackendHealth()
    health.refresh_from_flags(postgres_ok=probe_postgres(), redis_ok=probe_redis())
    return health
