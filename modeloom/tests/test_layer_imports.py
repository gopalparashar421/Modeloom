"""Import-boundary smoke: domain/application must not pull Flet or ML frameworks."""

from __future__ import annotations

import importlib
import sys


def _imported_names() -> set[str]:
    return set(sys.modules)


def test_domain_import_does_not_load_flet_or_ml() -> None:
    before = _imported_names()
    importlib.import_module("modeloom.domain")
    after = _imported_names()
    newly = after - before
    banned = {
        name
        for name in newly
        if name == "flet"
        or name.startswith("flet.")
        or name.split(".", 1)[0]
        in {
            "sklearn",
            "torch",
            "torchrl",
            "xgboost",
            "lightgbm",
            "catboost",
        }
    }
    assert not banned, f"domain imported banned modules: {sorted(banned)}"


def test_application_import_does_not_load_flet_or_ml() -> None:
    before = _imported_names()
    importlib.import_module("modeloom.application")
    after = _imported_names()
    newly = after - before
    banned = {
        name
        for name in newly
        if name == "flet"
        or name.startswith("flet.")
        or name.split(".", 1)[0]
        in {
            "sklearn",
            "torch",
            "torchrl",
            "xgboost",
            "lightgbm",
            "catboost",
        }
    }
    assert not banned, f"application imported banned modules: {sorted(banned)}"
