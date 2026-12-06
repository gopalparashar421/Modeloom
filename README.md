# Modeloom

A visual, drag-and-drop MLOps platform for building data pipelines, writing custom Python logic, training, optimizing, versioning, and deploying ML/DL models — across multiple frameworks, in one local tool.

Modeloom is a **local-first, open-source** app (built with [Flet](https://flet.dev/)) for solo, technical ML practitioners who are tired of re-writing the same boilerplate in notebooks and scripts. No third-party cloud accounts: your projects, datasets, and models stay on your machine.

![Modeloom Studio — expandable compound nodes on a dark canvas](docs/assets/studio-expandable-nodes.png)

## The signature idea: expandable nodes

Pipelines read at a glance as 4–6 **compound nodes** — Load Data › Prepare › Train Model › Evaluate › Save — and any compound node can be opened to reveal the atomic steps inside it. You get a pipeline a beginner can follow just by looking at it, without giving up the depth (or the Python) underneath:

- **Configure without code** — select a node and edit labeled, tooltip-guided parameters; peek at the Python it represents whenever you want to trust-but-verify.
- **Three starter templates** — scikit-learn (ML), PyTorch (DL), and TorchRL (RL) pipelines, pre-wired and expandable, so you learn the tool from finished work instead of lessons.
- **One connected platform** — Datasets, Experiments with analytics charts, a Model Registry, Deployments, and Settings that tell one consistent story about the same project.
- **Runs that feel real, then are real** — v0.1 simulates the full run loop (logs, progress, Experiments); from v0.2 Celery workers over Redis keep the UI responsive while models train.
- **Install only what you use** — a lean core app, with ML/DL/RL and other framework packs installed on demand from **Settings → Dependencies**.

## Status

**v0.1.0 — "The Canvas You Can Open"** proves the look, page structure, and expandable-canvas interaction with simulated runs. Real execution arrives release by release (scikit-learn → PyTorch → optimization/versioning → local deployment → TorchRL) without a UI rewrite. See the [roadmap](ROADMAP.md).

## Quick start (Compose web — primary path)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or equivalent Engine). From the repo root:

```bash
cp .env.example .env   # optional — compose has safe defaults
docker compose up --build
```

Open **http://localhost:8550**. On start the app applies Alembic migrations and seeds a demo universe. Port clashes: edit `.env` — see [docker/README.md](docker/README.md).

Stack today: **Postgres + Redis + app** (migrate-on-start). First-run onboarding (BYO DB URL or create-database; app-managed Redis/workers via the Docker SDK) is roadmap **E10** — until then Compose is the supported stranger path.

### What to try in v0.1

1. Open a starter template from Home (or a Recent project).
2. Rearrange nodes, expand a compound node via **Open**, tweak params in the Inspector.
3. Right-click the canvas / a node for command-backed menus.
4. Press **Run** — watch the simulated log; find the run under Experiments.
5. Visit **Settings → Dependencies** for curated packs (simulated install in v0.1) and live Postgres/Redis health.

### Contributor / spike note

Native desktop (`flet run` / `uv run python main.py --desktop`) is for contributors and spikes against the same localhost services — not the stranger first-run path.

```bash
cd modeloom
uv sync --group dev
uv run pytest
uv run python main.py --desktop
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
