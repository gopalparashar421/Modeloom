# Modeloom

A visual, drag-and-drop MLOps platform for building data pipelines, writing custom Python logic, training, optimizing, versioning, and deploying ML/DL models — across multiple frameworks, in one local tool.

Modeloom is a **local-first, open-source** app (built with [Flet](https://flet.dev/)) for solo, technical ML practitioners who are tired of re-writing the same boilerplate in notebooks and scripts. No third-party cloud accounts: your projects, datasets, and models stay on your machine via a **self-hosted Docker Compose stack** (Postgres + Redis + Flet web — primary run mode).

## The signature idea: expandable nodes

Pipelines read at a glance as 4–6 **compound nodes** — Load Data › Prepare › Train Model › Evaluate › Save — and any compound node can be opened to reveal the atomic steps inside it. You get a pipeline a beginner can follow just by looking at it, without giving up the depth (or the Python) underneath:

- **Configure without code** — select a node and edit labeled, tooltip-guided parameters; peek at the Python it represents whenever you want to trust-but-verify.
- **Three starter templates** — scikit-learn (ML), PyTorch (DL), and TorchRL (RL) pipelines, pre-wired and expandable, so you learn the tool from finished work instead of lessons.
- **One connected platform** — Datasets, Experiments with analytics charts, a Model Registry, Deployments, and Settings that tell one consistent story about the same project.
- **Runs that feel real, then are real** — background execution (Celery workers over Redis) keeps the UI responsive while models train, with live logs, progress, and metrics.
- **Install only what you use** — a lean core app, with ML/DL/RL and other framework packs installed on demand from inside the app.

## Status

**Pre-release — v0.1 "The Canvas You Can Open" is in development.** v0.1 proves the look, page structure, and expandable-canvas interaction with simulated runs; real execution arrives release by release (scikit-learn → PyTorch → optimization/versioning → local deployment → TorchRL) without a UI rewrite. See the [roadmap](ROADMAP.md) for the full sequence and what each release proves.

## Quick start (compose web)

```bash
cp .env.example .env   # optional
docker compose up --build
```

Then open `http://localhost:8550/modeloom`. The app entrypoint applies Alembic migrations (and idempotent demo seed) on start. Port clashes: edit `.env` — see [docker/README.md](docker/README.md).

Dev (package tests / shell without full stack):

```bash
cd modeloom
uv sync --group dev
uv run pytest
uv run python main.py --desktop   # optional; product primary is compose web
```

## Project documents

| Document | What it answers |
|----------|-----------------|
| [ROADMAP.md](ROADMAP.md) | **What** we're building and **why**, release by release |
| [AGENTS.md](AGENTS.md) | **How** it's built — architecture and accepted decisions |
| [CHANGELOG.md](CHANGELOG.md) | What changed in each version |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to set up, develop, and release |

## License

[MIT](LICENSE)
