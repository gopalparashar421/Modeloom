"""Dev entrypoint for the Flet app container (hot-reload on bind mounts).

Docker Desktop bind mounts (Windows/macOS -> Linux VM) do not deliver inotify
events into the container, so stock ``flet run`` (watchdog ``Observer``) never
hot-reloads. Force ``PollingObserver`` before importing the Flet CLI, then run
with recursive watch per https://flet.dev/docs/getting-started/running-app/
"""

from __future__ import annotations

import os
import sys

from watchdog import observers
from watchdog.observers.polling import PollingObserver

observers.Observer = PollingObserver  # type: ignore[misc, assignment]

from flet.cli import main

if __name__ == "__main__":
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
        ".flet,__pycache__,.pytest_cache,.ruff_cache",
        "main.py",
    ]
    raise SystemExit(main())
