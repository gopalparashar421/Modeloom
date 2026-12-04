"""Live probes for Postgres + Redis (compose stack)."""

from __future__ import annotations

import logging
import os

from modeloom.application.backend_health import BackendHealth

logger = logging.getLogger("modeloom.health")


def probe_postgres() -> bool:
    dsn = os.environ.get("DATABASE_URL", "").strip()
    if not dsn:
        return False
    try:
        import asyncio

        import asyncpg

        from modeloom.infrastructure.persistence.db_urls import asyncpg_dsn

        async def _ping() -> None:
            conn = await asyncpg.connect(dsn=asyncpg_dsn(dsn), timeout=3)
            try:
                await conn.execute("SELECT 1")
            finally:
                await conn.close()

        asyncio.run(_ping())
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
