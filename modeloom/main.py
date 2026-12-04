"""Thin entry shim — prefer `uv run --project modeloom python main.py`."""

from __future__ import annotations

import argparse

from modeloom.presentation.app import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Modeloom")
    parser.add_argument(
        "--desktop",
        action="store_true",
        help="Dev-only desktop view (product primary is compose web)",
    )
    args = parser.parse_args()
    run(web=not args.desktop)


if __name__ == "__main__":
    main()
