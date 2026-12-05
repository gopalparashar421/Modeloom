"""View Python snippets keyed by template + graph level (Plan 004)."""

from __future__ import annotations

from modeloom.application.code_preview import preview_python
from modeloom.domain.template_skeletons import SKLEARN_SKELETON, TORCH_SKELETON


def test_sklearn_root_and_train_level_snippets_differ() -> None:
    root = preview_python(SKLEARN_SKELETON.id, level="sklearn - Iris", at_root=True)
    train = preview_python(SKLEARN_SKELETON.id, level="Train")
    assert "sklearn" in root.lower() or "load" in root.lower()
    assert train != root
    assert "fit" in train.lower() or "RandomForest" in train


def test_torch_train_level_mentions_loop() -> None:
    text = preview_python(TORCH_SKELETON.id, level="Train")
    assert "epoch" in text.lower() or "for " in text


def test_unknown_template_returns_honest_stub() -> None:
    text = preview_python("unknown-tmpl", level="Pipeline", at_root=True)
    assert "not available" in text.lower() or "stub" in text.lower()
