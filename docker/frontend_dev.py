"""Dev entrypoint for the Flet app container.

Two modes (``MODELOOM_FLET_MODE``):

* ``run`` (default) — ``flet run --web`` with ``PollingObserver`` hot-reload
  (Docker Desktop bind mounts do not deliver inotify).
* ``debug`` — ``flet debug linux`` under Xvfb for Flutter DevTools (DDS via
  socat). Requires a working ``serious_python`` package step.

Web packaging (``flet debug web``) is not used here: Modeloom's Core deps
(asyncpg, psycopg, redis, …) are not Pyodide-installable, and compose needs
Docker-DNS access to Postgres/Redis from the Python process.
"""

from __future__ import annotations

import os
import sys


def _run_hot_reload_web() -> None:
    """``flet run --web`` with polling file watch for bind-mounted sources."""
    from watchdog import observers
    from watchdog.observers.polling import PollingObserver

    observers.Observer = PollingObserver  # type: ignore[misc, assignment]

    from flet.cli import main

    port = os.environ.get("MODELOOM_PORT", "8550")
    sys.argv = [
        "flet",
        "run",
        "--recursive",
        "--web",
        "--host",
        "0.0.0.0",
        "--port",
        str(port),
        "--ignore-dirs",
        ".flet,__pycache__,.pytest_cache,.ruff_cache,build",
        "main.py",
    ]
    raise SystemExit(main())


def _run_flutter_debug() -> None:
    """``flet debug linux`` — Flutter debug client + VM service for DevTools."""
    from flet.cli import main

    # DDS listens on 127.0.0.1 inside the container; entrypoint_dev.sh socat's
    # MODELOOM_DEVTOOLS_PORT → this internal DDS port for host access.
    dds_port = os.environ.get("MODELOOM_DDS_PORT", "8182")
    vm_port = os.environ.get("MODELOOM_VM_SERVICE_PORT", "8181")

    sys.argv = [
        "flet",
        "debug",
        "linux",
        "--yes",
        "--skip-flutter-doctor",
        "--log-format",
        "plain",
        "-v",
        ".",
        "--",
        f"--dds-port={dds_port}",
        f"--host-vmservice-port={vm_port}",
        "--disable-service-auth-codes",
    ]
    raise SystemExit(main())


if __name__ == "__main__":
    mode = os.environ.get("MODELOOM_FLET_MODE", "debug").strip().lower()
    if mode in ("run", "web", "hot-reload", "hot_reload"):
        _run_hot_reload_web()
    else:
        _run_flutter_debug()
