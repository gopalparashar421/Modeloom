"""Structured local logging bootstrap (AGENTS Observability)."""

from __future__ import annotations

import logging
import sys
from typing import Any


def configure_logging(*, debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        stream=sys.stderr,
        force=True,
    )


def log_event(logger: logging.Logger, message: str, **fields: Any) -> None:
    """Log a state transition with structured key=value fields (no secrets)."""
    extras = " ".join(f"{k}={v}" for k, v in fields.items() if v is not None)
    logger.info("%s %s", message, extras)
