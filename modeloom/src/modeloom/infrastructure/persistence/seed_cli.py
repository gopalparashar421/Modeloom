"""CLI: idempotent demo seed (entrypoint after migrate)."""

from __future__ import annotations

import logging
import os

from modeloom.infrastructure.persistence.postgres_adapter import PostgresPersistence
from modeloom.infrastructure.persistence.seed import seed_demo_universe

logger = logging.getLogger("modeloom.seed")


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    if os.environ.get("MODELOOM_SEED_ON_START", "1") != "1":
        logger.info("Skipping seed (MODELOOM_SEED_ON_START!=1)")
        return
    store = PostgresPersistence.from_env()
    try:
        seed_demo_universe(store)
        logger.info("Demo universe seeded (idempotent)")
    finally:
        store.close()


if __name__ == "__main__":
    main()
