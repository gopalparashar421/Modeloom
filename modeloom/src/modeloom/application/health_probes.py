"""Live probes for Postgres + Redis (compose stack)."""

from __future__ import annotations

import logging
import os

import psycopg

from modeloom.application.backend_health import BackendHealth
from modeloom.infrastructure.persistence.db_urls import asyncpg_dsn

logger = logging.getLogger("modeloom.health")


def probe_postgres() -> bool:
    """Sync probe via psycopg — safe to call from Flet's running asyncio loop."""
    dsn = os.environ.get("DATABASE_URL", "").strip()
    if not dsn:
        return False
    try:
        # asyncpg_dsn normalizes to postgresql:// which psycopg accepts.
        with psycopg.connect(asyncpg_dsn(dsn), connect_timeout=3) as conn:
            conn.execute("SELECT 1")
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
