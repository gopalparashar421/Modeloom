# Modeloom — Architecture (Master)

> Architecture source of truth for Modeloom. Product WHAT/WHY lives in `ROADMAP.md`; implementation work must respect the Accepted decisions below and call out any conflict explicitly.

> **Changes:** this document has no changelog of its own. All notable changes — including the architecture history formerly kept here — live in the repo-root [`CHANGELOG.md`](CHANGELOG.md), the project's only changelog (Keep a Changelog format, generated from Conventional Commits; see `CONTRIBUTING.md` → Releasing and ADR-012). Record architecture *decisions* below in the ADR log, not change history.

## Purpose

Modeloom is a local-first, single-user, open-source Flet desktop application for visually building ML/DL/RL pipelines as node graphs — from scratch to deployment — for solo, technical ML practitioners. v0.1 is an interactive, fully stubbed UI; real execution (scikit-learn → PyTorch → optimization/versioning → local deployment → TorchRL) arrives in later roadmap releases without a UI rewrite.

**Architectural intent in one sentence:** keep the *graph model* and *node schemas* honest and framework-agnostic from day one, keep all execution behind a replaceable boundary, and never let the Flet presentation layer become the system.

## High-Level Architecture

Layered architecture (dependencies point downward only; domain imports nothing from Flet or ML frameworks):

```mermaid
graph TB
    subgraph Presentation["Presentation — Flet (only layer that imports flet)"]
        Shell["App shell: nav, routing, theme/tokens, context menus"]
        Pages["Pages: Home, Datasets, Experiments/Analytics, Registry, Deployments, Settings"]
        Studio["Studio: node library, CanvasViewport, inspector, logs"]
        Charts["Analytics views (flet-charts)"]
    end
    subgraph Application["Application — session & use-case orchestration"]
        Session["Project session state (selection, canvas level, undo)"]
        Commands["Command registry: one definition per action (toolbar = menu = shortcut)"]
        Sim["Run simulation use-cases (v0.1)"]
        CodePrev["Graph→Code preview use-case"]
        Installer["Dependency installer use-cases (packs, progress, logs)"]
    end
    subgraph Domain["Domain — pure Python, no flet / sklearn / torch imports"]
        Graph["Canonical graph model: nodes, ports, edges, subgraphs (≤2 levels)"]
        Catalog["Node catalog: node defs + param schemas mapped to real library APIs"]
        Templates["Starter templates: sklearn ML / Torch DL / TorchRL RL"]
        Packs["Dependency pack definitions (mirror pyproject extras)"]
    end
 subgraph Infrastructure["Infrastructure — replaceable adapters"]
 StubSvc["Stub services: simulator, code-preview snippets, seed data"]
 Persist["Postgres adapter: Alembic + SQLModel/psycopg (ADR-014); URL from onboarding"]
 InstallSvc["Installer: uv/pip subprocess, streamed output (app process)"]
 DockerSdk["Docker SDK: start/stop Redis + workers (ADR-015)"]
 Broker["Redis: Celery broker + result/event channel"]
 Workers["Celery workers (v0.2+): ml / dl / rl queues, framework executors, registry store"]
 end
    Presentation --> Application
    Application --> Domain
    Application --> Infrastructure
    Infrastructure -. implements ports defined by .-> Application
 Application -. enqueue run (graph JSON + run_id), subscribe events .-> Broker
 Application -. onboarding / ensure running .-> DockerSdk
 DockerSdk --> Broker
 DockerSdk --> Workers
 Broker --> Workers
```

**Current reality (2026-12-02):** none of the above exists. Repo = `modeloom/main.py` (hello-world stub), `modeloom/pyproject.toml`, product `README.md` + `CONTRIBUTING.md`. Everything below is target architecture plus explicit risks, not a description of built code.

## Components

| Component | Responsibility | Must never |
|-----------|---------------|------------|
| App shell | Window, persistent navigation, routing between the 7 pages, dark theme/design tokens, global dialogs/toasts | Hold pipeline/business state |
| Studio / CanvasViewport | Owns viewport transform (pan/zoom), node rendering, drag, port-to-port edge creation, edge/grid rendering, breadcrumb for graph level | Know what a node *means*; depend on a specific ML framework |
| Inspector | Renders a node's param form **from its schema**, tooltips/help, View Python tab | Hand-code per-node forms that can drift from schemas |
| Node library | Search/browse over the node catalog, grouped (compound first-class; Custom Python under Advanced) | Contain node definitions itself — it renders the catalog |
| Canonical graph model | Typed nodes/ports/edges; compound node = reference to a subgraph; JSON-serializable at all times; validity rules (e.g. depth ≤ 2, typed port compatibility) | Import Flet; store UI-only state (pixels belong to view state, not the domain graph — positions are session/view data attached to nodes, kept separable) |
| Node catalog & schemas | Single source of truth for node types, categories, ports, param schemas (type, default, range, help/tooltip text) and each node's mapping note to the real sklearn/Torch/TorchRL API it anticipates | Let presentation invent parameters; accept params with no plausible real-API counterpart without an explicit "UI-only" flag |
| Templates | Versioned, declarative graph documents in `domain/templates/` (builders + registry); Home/Studio open via `application.open_template` → `build_studio_page(session=…)` | Hard-code graphs inside view code; invent `type_id`s outside `NODE_CATALOG` |
| Platform pages | `presentation/pages/**` (Home/Datasets/Registry/Deployments/Settings shell) render Plan 002 seed/adapter IDs only; Home opens Studio via `open_template` / `create_empty_project` / `open_project`; General prefs = `app_state` key `settings.general`; pack install display = `settings.pack_install_state` (Plan 009); Registry is **render-only** (writes via Plan 007 `record_run_artifacts`) | Invent per-page names/IDs; write pack state from Settings General; invent Registry lineage |
| Stub services | Simulated run lifecycle (queued→running→succeeded/failed/cancelled with logs/progress/metrics events), hand-written code-preview snippets per template, consistent seed data so all pages tell one story | Pretend to execute; leak "stub-ness" inconsistencies across pages (names/IDs must agree) |
| Persistence (Postgres adapter) | All durable state behind one adapter over **Postgres** (ADR-014): tables for projects/graphs/datasets-metadata/runs/models/install-state; artifacts as local paths / Docker volumes. Schema via **Alembic**; app + workers + migrate use **SQLModel + sync psycopg** (`postgresql+psycopg://` only). Interface-first so pages never open raw connections | Scatter SQL/driver calls across views; store graph state only as UI control state; require third-party cloud accounts; add a second Postgres client beyond psycopg |
| Command registry & context menus | Every user action (run, expand, duplicate, delete, …) is defined **once** as a command with label, icon, shortcut, enablement rule; toolbars, inspector buttons, keyboard shortcuts, and right-click menus are all rendered from it. Menus are built per target (canvas / node / edge / port / list row) by filtering commands for that target | Hand-write menu items that duplicate toolbar logic; menu-only actions with no command definition |
| Analytics (flet-charts) | Experiments dashboard + Home mini-chart, rendered from the shared run/metric data model | Chart stub series directly inside view code; a second metrics model just for charts |
| Dependency installer (Settings → Dependencies) | Lists packs (from Domain pack definitions mirroring `pyproject.toml` extras), shows installed state/version/size, runs install/upgrade/remove as a streamed subprocess, reports Redis/worker health (app-managed containers) and Postgres health (onboarding connection) separately | Free-text package names; installs on the UI thread; installing the frameworks the *running worker* is using without a restart warning |
| First-run onboarding | Collects Postgres setup (**BYO connection URL** or **create a database**); persists the chosen `DATABASE_URL`; asks Infrastructure to start **Redis** and **Celery workers** via the **Docker SDK for Python** once Docker Engine is available | Skip backend setup into a fake “explore anyway” mode; require the user to hand-run `docker compose` for Redis/workers as the product path |
| Background task plane (Celery + Redis) | UI enqueues a run (validated graph JSON + `run_id`); Redis is broker + event channel; Celery workers execute per-framework queues (`ml`, `dl`, `rl`) and stream progress/logs/metrics back; cancellation via task revoke. v0.1 keeps the simulator behind the identical port; Redis + workers are **app-started via Docker SDK** after onboarding (ADR-007 / ADR-015) | Training/serving work in the UI process; UI importing sklearn/torch/torchrl; treating a missing Redis/Postgres stack as a soft “explore anyway” mode |

## Runtime Flows

**Open template → simulate run (v0.1, the flow that must feel real):**
Home (template card) → Studio loads template graph document → user drags/wires/expands (CanvasViewport mutates session view state; domain validates connections) → select node → inspector renders schema-driven form → Run → Application asks the run-service *port* (simulator today, executor later) → simulator emits ordered run events carrying `run_id` → bottom logs + node status badges update → run summary appears in Experiments; any produced "model" appears in Registry. Same names/IDs everywhere.

**Expand a compound node:** Studio swaps the visible graph level to the node's subgraph (breadcrumb: Pipeline › Train Model), preserving per-level viewport state in the session. Returning restores the parent level exactly as left. Depth is capped at 2 by the domain model, not by hiding a button.

**View Python:** Application derives a preview from the current graph level: v0.1 serves the template's hand-written snippet; later releases generate from node schemas. Presentation only displays text — it never builds code strings.

**Right-click (any surface):** Flet `ContextMenu` wraps the surface (verified: it wraps one content control, with `secondary_items` for the right button, `on_select`/`on_dismiss`, and programmatic `open()` at global/local positions). Presentation asks Application for the menu of the *hit target* (node vs edge vs canvas vs row), Application builds it from the command registry with current enablement, and selection dispatches the same command object the toolbar would. Because the control wraps a single content, canvas and each node/list-surface carry their own wrapper — dynamic per-target items are recomputed before opening, never cached from a previous target.

**First-run onboarding (product entry):** App start with no saved backend config → onboarding screen → user either pastes a Postgres connection URL or creates a database → Application persists `DATABASE_URL` → Infrastructure uses the **Docker SDK for Python** to start Redis and (from v0.2) Celery worker containers → health probes pass → Home/Studio. Subsequent launches reuse the saved DB URL and ensure Redis/workers are running (start if stopped). Docker Engine unavailable or create/URL failure → unhealthy with guided recovery on the same screen / Settings, not a soft explore mode.

**Background run (v0.2+, replaces the simulator behind the same port):** Run → Application validates the graph (Domain) → enqueue Celery task (graph JSON, `run_id`, queue by framework) → worker emits run events to Redis (channel per `run_id` + result backend for final state) → Presentation subscription updates node badges, logs, and E8 charts live → cancel dispatches revoke. Worker loss/Redis unavailability surfaces as a first-class run state (`ExecutionError` with context), not a frozen spinner.

**Install a dependency pack (v0.2 real; v0.1 simulated):** Settings → Dependencies → Install → Installer spawns `uv pip install` (project environment) for the pack's extra as a subprocess — deliberately *not* a Celery task, since Celery workers themselves depend on installed packs (bootstrap paradox) — streams stdout/stderr into the page log, then re-probes installed versions. Installing a pack in use by running workers ends with an explicit "restart workers to apply" state.

## Data Boundaries

- **Trust/use boundary — Custom Python:** in v0.1 code is *displayed, never executed*. From the first real-execution release, user code and training run **out-of-process** (worker subprocess; UI process imports no ML frameworks), with explicit user action to run — never on graph load/open. (ADR-007)
- **Data boundary — this machine only:** projects, datasets, artifacts, and logs live on the user's machine, including inside local Docker volumes (ADR-014). Network traffic is limited to `localhost` / the Docker network the app manages; no third-party cloud, no hosted accounts, no telemetry leaves the machine. The app database connection is chosen at onboarding (BYO URL or create-database) and stored locally (uncommitted env / app config — never committed secrets); datasets are referenced by local path (or copied into a local volume) only at user request.
- **Serialization boundary:** the canonical graph must round-trip through plain JSON (dicts/dataclasses) at every stage. If it can't be JSON, it doesn't belong in the domain model. This is what makes templates, save/load, and future codegen cheap.
- **Stub/reality boundary:** Presentation and Application consume run events and page data through service interfaces only. Swapping simulator → Celery executor (v0.2) must be an Infrastructure change, invisible to views.
- **Installer boundary:** The app installs *only* the curated packs declared in `pyproject.toml` optional-dependencies, into the project's own environment, only on explicit user click, with full streamed logs. No arbitrary package names in v1. Redis and workers are **not** pip packages — they are containers the app starts via the Docker SDK (ADR-015). Docker **Engine** remains an external prerequisite the app detects/guides; the app never silently installs system services or the Docker daemon itself.
- **Broker boundary:** Redis carries task messages, run events, and results — treat everything in it as local-machine trusted but integrity-unverified: workers re-validate graph JSON against Domain rules before executing (a stale/hand-edited queue message must fail validation, not execute).

## Dependencies

**Structure (implemented in `modeloom/pyproject.toml`, 2026-12-02):** a lean **core** that is always installed, plus named **packs** (`[project.optional-dependencies]`) that mirror Settings → Dependencies in the app — the user installs packs manually from the UI (ADR-011). Dev tooling lives in `[dependency-groups]`, never shipped to users. Verdict key: **Core** = always installed · **Pack** = kept, in the named optional pack · **Removed** = deleted from `pyproject.toml`.

**Flet platform note (canvas re-verified 2026-12-04 on locked 1.1.4, see DD-002 / ADR-005):** edges via `flet.canvas`; freeform node move via `GestureDetector` pan (not `Draggable`); `ContextMenu` wrap + `secondary_items`; **Studio canvas = Composition A** (`InteractiveViewer` + Stack + Canvas, with `pan_enabled` toggled during node drag). `flet-charts` and `flet-code-editor` are official Flet packages (v1.1.4).

### Group 1 — Core: app shell & UI (always installed)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `flet` | **Core** | The UI framework; Presentation layer only. |
| `flet-charts` | **Core — added** | Official Flet charts; powers the E8 analytics dashboard. Replaces any need for plotting libs in the UI process. |
| `flet-code-editor` | **Core — added** | Official Flet code editor; powers View Python and the Custom Python node surface without a custom editor build. |
| `pydantic` | **Core — added** | The schema/validation engine for domain models, node param schemas, and app settings. We do **not** hand-roll JSON-schema/validation machinery (see Reuse Audit). |
| `python-dotenv` | **Core — added** | Loads the local `.env` (`DATABASE_URL`, Redis URL, service ports). This is the correct package — the removed `dotenv` (Group 9) was a different, ambiguous one. |
| `alembic` | **Core — added (ADR-014)** | Schema migrations; entrypoint runs `alembic upgrade head` on every app start (idempotent). Hand-written numbered revisions only — **no** `--autogenerate`. |
| `sqlmodel` | **Core — added (ADR-014)** | Table/schema models for Postgres; numbered Alembic migrations apply `SQLModel.metadata` (not raw SQL scripts). |
| `psycopg[binary]` | **Core — added (ADR-014); sole driver (Plan 012)** | Sync Postgres driver for SQLModel sessions, Alembic, health probes, and Celery workers (v0.2+). |
| `asyncpg` | **Removed (Plan 012 / ADR-014 amendment)** | Dual-driver + dual-DSN complexity dropped; app uses the same sync psycopg path as migrate/workers. |
| `networkx` | **Core — added (Plan 002)** | Cycle/topo/reachability inside domain graph services (Reuse Audit); not hand-rolled. |
| `supabase` | **Removed (ADR-014)** | Was Core under ADR-013; persistence is direct Postgres — no PostgREST/Auth/Storage client. |

### Group 2 — Core: background task plane (always installed)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `celery` | **Core** | User-chosen task queue for heavy work (training, evaluation, sweeps) from v0.2; see ADR-007 for its local-operating conditions. |
| `redis` (client) | **Core** | Celery broker/result + run-event channel client. The Redis **server** is a container the app starts via Docker SDK (ADR-015), not a pip package (DD-007). |
| `docker` (Docker SDK for Python) | **Core — planned (ADR-015)** | App-managed lifecycle for Redis and Celery worker containers from onboarding / Settings. Docker **Engine** stays an external host prerequisite. |

### Group 3 — Pack `data`: shared execution foundation

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `numpy` | **Pack: data** | Foundation of every execution pack. |
| `pandas` | **Pack: data** | Dataset loading/preview in workers and Datasets page (real data from v0.2). |
| `joblib` | **Pack: data** | Model/artifact persistence for sklearn-era executors and registry files. |
| `matplotlib` | **Pack: data** | Worker-side static plots/reports only; interactive UI charts are flet-charts' job. |
| `tqdm` | **Pack: data** | Progress reporting inside workers, mapped onto run events. |

### Group 4 — Pack `ml`: classical ML (v0.2)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `scikit-learn` | **Pack: ml** | Primary ML framework; first real executor. |
| `xgboost` | **Pack: ml** | Gradient-boosting estimator family (node options, not infrastructure). |
| `lightgbm` | **Pack: ml** | Gradient-boosting estimator family; complements XGBoost. |
| `catboost` | **Pack: ml** | Gradient-boosting estimator family with native categorical handling. |
| `feature-engine` | **Pack: ml** | scikit-learn-compatible transformers for preprocessing nodes. |
| `statsmodels` | **Pack: ml** | Statistical/inference models scikit-learn doesn't cover. |
| `shap` | **Pack: ml** | The one model-explanation library for ML (see removals: `interpret`). |

### Group 5 — Pack `dl`: deep learning (v0.3)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `torch` | **Pack: dl** (+ `rl`) | Primary DL framework; also TorchRL's base. |
| `torchvision` | **Pack: dl** | Vision datasets/models for the DL starter's family. |
| `accelerate` | **Pack: dl** | Device/distributed training abstraction for Torch workers (see removals: `lightning`). |
| `einops` | **Pack: dl** | Tensor rearrangement utility, standard in Torch codebases. |
| `timm` | **Pack: dl** | Pretrained vision model zoo for Torch. |
| `torchmetrics` | **Pack: dl** | Metric implementations feeding live run charts. |
| `torchinfo` | **Pack: dl** | Model summaries for inspector/preview surfaces. |
| `captum` | **Pack: dl** | The one model-explanation library for Torch models. |

### Group 6 — Pack `rl`: reinforcement learning (v0.6)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `torchrl` | **Pack: rl** | The chosen RL framework (roadmap template + executor). Single RL ecosystem by decision — see removals. |
| `gymnasium` | **Pack: rl** | Standard RL environment interface TorchRL builds on. |

### Group 7 — Packs `tuning` / `versioning` / `deploy` (v0.4–v0.5)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `optuna` | **Pack: tuning** | The chosen hyperparameter-optimization framework (see removals: its two duplicates). |
| `dvc` | **Pack: versioning** | Git-friendly local data/model versioning; fits solo/local. |
| `fastapi` | **Pack: deploy** | Local model-serving API (v0.5). |
| `uvicorn` | **Pack: deploy — added** | Required ASGI server for FastAPI; was missing — FastAPI alone cannot serve. |
| `evidently` | **Pack: deploy** | Drift/quality monitoring for deployed models (v0.5+). |

### Group 8 — Development support (dependency-group `dev`, never shipped)

| Dependency | Decision | Verdict |
|------------|----------|---------|
| `pytest` | **Dev — added** | Test runner; the repo had no test tooling at all. |
| `ruff` | **Dev — added** | Lint/format in one tool; configured by `modeloom/ruff.toml`; keeps a future multi-contributor OSS repo consistent. |
| `pre-commit` | **Dev — added** | Runs the repo-root `.pre-commit-config.yaml` (file hygiene, Ruff lint/format, `uv.lock` sync on `pyproject.toml` changes, Commitizen `commit-msg` check). Setup: `uv run --project modeloom pre-commit install` **and** `... install --hook-type commit-msg` (or `task setup`). Common tasks are wrapped in the repo-root `Taskfile.yml` (`task --list`). |
| `commitizen` | **Dev — added** | Local release automation (ADR-012): Conventional-Commits → SemVer bump + `CHANGELOG.md` generation, no CI. Config in repo-root `.cz.toml`; commit-message check runs as its `commit-msg` pre-commit hook. |

### Group 9 — Removed (deleted from `pyproject.toml`)

| Dependency | Verdict — why removed |
|------------|------------------------|
| `supabase` | Removed under ADR-014 — persistence is Postgres + Alembic + SQLModel/psycopg only. |
| `asyncpg` | Removed under Plan 012 / ADR-014 amendment — sole driver is sync psycopg. |
| `dask`, `grpcio` | Scale-out/RPC machinery duplicating the Celery task plane; solo-local needs neither. |
| `ray[rllib]` | Largest overlap in the file: duplicates Celery (distribution) *and* TorchRL (RL). Removing it is the single biggest install-size win. |
| `lightning` | Training-loop framework overlapping `accelerate` + raw Torch, which the DL pack already commits to. One training abstraction, not two. |
| `stable-baselines3`, `cleanrl`, `tianshou` | Three more RL frameworks overlapping the chosen TorchRL. One RL ecosystem; SB3-style ready algorithms can be revisited as TorchRL content, not a second framework. |
| `scikit-optimize`, `rustuna` | Bayesian-optimization duplicates of Optuna (rustuna is also an obscure single-purpose clone). One tuner. |
| `interpret` | Interpretability duplicate — SHAP (ML) + Captum (DL) already cover explanation. |
| `category-encoders` | Encoding toolkit overlapping sklearn encoders + feature-engine, which the ML pack keeps. |
| `mlxtend` | Grab-bag utilities overlapping scikit-learn/feature-engine. |
| `skops` | Persistence/sharing format overlapping joblib's registry role; Hub sharing is not in the roadmap. |
| `pyod`, `river`, `filterpy` | Single-niche libraries (outlier detection, online learning, Kalman filtering) with no corresponding nodes/epics. (`filterpy`-style state-space needs are revisited only if the time-series pack demands it.) |
| `jupyterlab` | A development *environment*, not an app dependency; notebooks are the user's external tool (and Modeloom's workflow alternative), not a runtime requirement. Very large. |
| `dotenv` | Ambiguous/wrong package (the ecosystem standard is `python-dotenv`, and this is not it). Config is stdlib environment variables for now; add `python-dotenv` deliberately if a `.env` workflow is ever adopted. |

### Group 10 — Future packs (claimed by the user; NOT in `pyproject.toml` yet)

These were previously removed for having no epic. The user has since claimed them (2026-12-04), so they return as **named future packs** — added to `pyproject.toml` only when their feature is scheduled, so nobody installs them today. Priority order is the user's: **time-series > probabilistic/simulation > GNN**.

| Future pack | Dependencies (decision) | Verdict |
|-------------|------------------------|---------|
| `timeseries` (first of the futures) | `sktime` **restore**, `arch` **restore**, `tsfel` **restore**; `statsmodels` already in `ml` | The user's stated priority — time-series modelling is a real Modeloom workload, not a niche. sktime is the framework (forecasting/classification with an sklearn-like API), `arch` covers volatility/GARCH, `tsfel` covers feature extraction. |
| `timeseries` — sequence models | `hmmlearn` **from the user's fork**: [gopalparashar421/hmmlearn](https://github.com/gopalparashar421/hmmlearn) as a pinned git dependency | HMM support is a first-class want. Pin an exact commit in `uv.lock` at adoption; the fork (upstream hmmlearn is in limited-maintenance mode) is maintained by the project owner, which is precisely why the fork exists. Node schemas for HMMs should mirror its sklearn-like API. |
| `probabilistic` | `pymc` **restore (primary)**, `arviz` **restore**, `pyro-ppl` **deferred** | Bayesian modelling gets a dedicated **Probability & Simulation page** (see ROADMAP → Later), not nodes shoehorned into the ML canvas. PyMC + ArviZ (sampling + diagnostics/posterior plots rendered via flet-charts/matplotlib) is the one stack; Pyro stays deferred as the Torch-native alternative — adopting both PPLs on day one is the original duplication mistake. |
| `compute` | `numba` **restore** | See the numba note below — a worker-side accelerator for custom kernels, not a general training speed-up. Part of the simulation story (Monte Carlo inner loops) as much as training. |
| `gnn` (last of the futures) | `dgl` **restore** | GNN support is wanted, explicitly *after* time-series. At adoption, re-verify DGL↔Torch ↔ Python 3.14 compatibility first — DGL's release cadence has historically lagged Torch's, so this pack may need version pins the other packs don't. |
| *(Monte Carlo simulation)* | *no new dependency initially* | Monte Carlo runs on `numpy`/`scipy` (data pack — `scipy` declared directly as of 2026-12-04 since simulation code imports it) vectorization, accelerated by the `compute` pack (numba) for path-wise loops. Lives on the Probability & Simulation page with the Bayesian tooling. A dedicated engine (e.g. a QuantLib-class library) is only revisited if finance-grade instruments become a goal. |

**On numba ("isn't it good for faster training?"):** Mostly no for Modeloom's named frameworks — scikit-learn, XGBoost/LightGBM, and Torch are already compiled/GPU code; numba cannot accelerate their internals, and wrapping their calls changes nothing. Where numba genuinely earns its keep is *custom* numeric code the user writes: Custom-Python-node kernels, feature engineering loops, RL environment step functions, HMM/Monte-Carlo inner loops. Hence `compute` as an opt-in worker pack — right tool, scoped claim, and its `llvmlite` wheel lag on new Pythons is contained to users who install that pack.

**Lock status:** refreshed 2026-12-06 for Plan 012 (`asyncpg` out; sole `psycopg[binary]` + SQLModel). Still open: per-pack *install* smoke tests (starting with `ml`); Python `>=3.14` remains an aggressive floor for ML wheel availability (DD-001).

## Open-Source Reuse Audit ("are we reinventing anything?")

Reviewed 2026-12-04 across the whole application, not just ML. Verdict per area — **Adopt** means an existing solution is (now) the design; **Custom (justified)** means building it *is* the product.

| Area | Verdict | What we use / why custom |
|------|---------|--------------------------|
| Backend (DB + migrations) | **Adopt** | Postgres via onboarding (**BYO URL** or **create-database**) + **Alembic** + **SQLModel / psycopg** (ADR-014). No self-hosted Supabase/PostgREST stack. Artifacts = local paths/volumes. Compose Postgres remains a **dev convenience**, not the sole product entry. |
| Background jobs / scheduling | **Adopt** | Celery + Redis (ADR-007); Redis/workers started via **Docker SDK** (ADR-015). The canvas *executor* (graph → task sequence) is custom; the queue underneath is not. |
| Charts / code editing | **Adopt** | Official `flet-charts`, `flet-code-editor` (ADR-010). |
| Param schemas → forms + validation | **Adopt** | **Pydantic** models are the schema source of truth (added to core 2026-12-04); the inspector *renders* them. Hand-rolled schema dicts/validators would be reinvention. Settings/config likewise ride Pydantic + `python-dotenv`. |
| Graph validation / traversal algorithms | **Adopt (internals)** | Domain graph *model* stays custom (it is the product's data), but cycle detection, topological order, and reachability use **NetworkX** inside domain/application services (Core — Plan 002). |
| Node editor canvas | **Custom (justified)** | No Flet node-editor exists (verified ecosystem search, ADR-005). This is the product's core differentiator — the one place reinvention is the point. |
| Expandable-node UX, command registry, templates, node catalog content | **Custom (justified)** | The product's identity and content. The registry is a thin pattern (standard command pattern), not a framework. |
| Experiments / model registry | **Custom, deliberately — with an exit** | MLflow is the obvious open-source incumbent. We build registry *views* over Postgres tables because the registry is woven into the canvas UX (lineage from a node), but run/metric field naming should stay MLflow-compatible so an MLflow backend/export remains possible instead of becoming a migration. Revisit if users ask for MLflow interop by name. |
| Data/dataset versioning | **Adopt (deferred)** | DVC (pack `versioning`, v0.4) rather than a home-grown file-version scheme. |
| Hyperparameter optimization | **Adopt** | Optuna (pack `tuning`); its own study storage/dashboard concepts are reused, not re-skinned from scratch. |
| Model serving | **Adopt (deferred)** | FastAPI + uvicorn (pack `deploy`). BentoML-class serving frameworks are the revisit candidate only if packaging/ops outgrow plain FastAPI. |
| Dependency installation | **Adopt** | The installer drives **uv** (ADR-011); we build only the UI and pack definitions, never resolver logic. |
| Logging / errors | **Adopt (stdlib)** | Python `logging` with structured fields (Observability section); no custom log framework, no cloud error SaaS (local-first). |
| Migrations | **Adopt** | **SQLModel** table models + **hand-written numbered Alembic** revisions (Plan 002 / ADR-014). No `--autogenerate`. Entrypoint runs `alembic upgrade head` on every app start — migrations must stay **idempotent** so repeated starts are safe. |
| Packaging / containers / quality gates | **Adopt** | Docker Engine + Docker SDK for app-managed Redis/workers; Compose retained for **dev/app image** bring-up; Ruff, pre-commit, pytest, Commitizen (ADR-012). |

### Prefab (PrefectHQ) vs Flet — compatibility verdict

[Prefab](https://github.com/PrefectHQ/prefab) is a Python DSL whose component tree compiles to a JSON protocol rendered by a **bundled React/shadcn frontend**, aimed at MCP Apps and agent-generated UIs. Flet renders its own control tree through its Flutter-based client. These are **parallel, alternative presentation stacks**:

- **Not compatible as components:** Prefab controls cannot be placed inside a Flet page (no shared widget tree, state model, or event bus), and Flet controls cannot appear inside Prefab. Mixing them in one screen would mean embedding one app inside the other via a web view — breaking Modeloom's theming, canvas gestures, and context menus. **Decision: not adopted for Modeloom's UI; Flet remains the single presentation stack (ADR-001).**
- **Compatible at the system level only:** both are Python, so a *separate* Prefab surface could one day share Modeloom's backend (Postgres/Celery) — e.g. an agent-facing MCP app that renders run results. That is a future, separate product surface (not a v0.x item), and it would integrate through the backend, never through widget embedding.
- Prefab's protocol-first idea does validate one Modeloom choice independently: declarative, serializable UI-adjacent models (our JSON graph + Pydantic schemas) age better than imperative widget state.

## Quality Attributes (targets to validate, not guarantees)

- **Canvas feel (validates first):** drag/connect/pan/zoom at ~30 visible nodes per level with no perceptible lag; edge redraw tracks node drag continuously. If Flet can't hit this, the product premise changes — hence the spike gate.
- **Learnability:** an unaided first-time user can explain a loaded template and expand/return from a compound node (idea-doc assumption tests).
- **Installability (open-source, solo users):** lean Core pip install (Flet stack + Celery/Redis clients + Docker SDK + Alembic/SQLModel/psycopg); framework packs are installed explicitly from Settings → Dependencies; **runtime** requires Docker Engine plus a configured Postgres (onboarding BYO URL or create-database) and app-managed Redis/workers. Missing Redis/Postgres = unhealthy backend with guided onboarding/Settings recovery — not a supported degraded explore mode (ADR-007 / ADR-015).
- **Replaceability:** simulator ↔ Celery executor swap touches Infrastructure only; adding a node = catalog entry (+schema), not view code.
- **Responsiveness:** long training never blocks the UI (Celery workers, ADR-007); installs never block the UI (streamed subprocess, ADR-011); chart updates from live run events must throttle to a sane refresh cadence rather than re-render per event.

### Observability (architecture requirement)

- **Normal (always-on, local, low-volume):** structured local log lines for key state transitions — app started (`flet_version`, `session_id`), project/template opened (`project_id`, template id), graph level changed, run lifecycle transitions (`run_id`: started/finished/failed/cancelled with duration), persistence writes. No secrets, no dataset contents, no user code in logs.
- **Debug (opt-in, disposable):** verbose canvas gesture/transform events, event-stream dumps per run, schema-validation detail. Off by default; safe to enable in a GitHub issue report.
- **Error taxonomy (use consistently):** `GraphValidationError` (bad wiring/depth/port type), `CatalogError` (unknown node/param), `StubServiceError`, `PersistenceError`, `ExecutionError` (future, carries worker exit context), `CanvasCapabilityError` (Flet behavior the viewport can't support — the spike's early-warning signal). Correlation keys: `session_id`, `project_id`, `run_id` on every run-related line.

## Problem Areas / Design Debt Registry

| ID | Area | Current state | Optimal state | Priority |
|----|------|---------------|---------------|----------|
| DD-001 | Dependencies & packaging | **Segmented 2026-12-02:** core (5) + packs (`data/ml/dl/rl/tuning/versioning/deploy`) + dev group implemented in `pyproject.toml`; `uv lock` resolution succeeded (226 packages). Remaining: per-pack *install* smoke tests unproven; Python ≥3.14 floor still aggressive for ML wheels | Pack installs smoke-tested (ML pack minimum) on the target Python | **High** (was Critical) |
| DD-002 | Flet version truth | **Canvas-scope re-verified 2026-12-04** on locked `flet==1.1.4` (`spikes/canvas/API_NOTES.md`): use `flet.canvas.Canvas` (not `ft.Canvas`); InteractiveViewer / GestureDetector / ContextMenu signatures recorded. Broader app APIs still re-check as features land | Full app surfaces re-verified against lockfile as they are built | **Medium** (was High — spike gate portion done) |
| DD-003 | Canvas technology | **Resolved (ADR-005, 2026-12-04):** Composition A only (`InteractiveViewer` + Stack + `flet.canvas` edges); manual viewport (B) rejected — no fallback retained | Studio (Plan 003) implements A behind `CanvasViewport` | **Closed** |
| DD-004 | Graph semantics vs DL/RL reality | Product language is DAG/edges; DL has a training loop, RL an env↔agent cycle | **Resolved (2026-12-05, Plan 005 Task 1):** Domain graph stays a **DAG** (cycles rejected). Iteration lives inside **compound** nodes. Expanded Train/Agent views are an **unrolled one-iteration DAG** plus a UI-only `loop_boundary` node declaring `loop_kind` (`epoch`/`batch`/`episode`) — never cyclic edges or fake linear “cycle” wiring. | **Closed** |
| DD-005 | Persistence | **In revision (ADR-014 + Plan 012 + ADR-015):** Postgres + Alembic + SQLModel/psycopg (sole driver). Product path is onboarding **BYO URL or create-database**; Compose Postgres stays a dev convenience until E10 lands | Prove migrate-on-start + health UX against onboarding-chosen `DATABASE_URL`; multi-connection model stores deferred | **High** |
| DD-006 | Repo shape | Project nested in `modeloom/` subdir of the repo root; README carries the product pitch (no screenshot yet); no package structure or tests yet | Implementation defines package layout honoring the layer boundaries above; README gains a screenshot when v0.1 exists | Medium |
| DD-007 | Celery/Redis on a solo Windows machine | Celery lacks native Windows prefork; bare-metal Redis on Windows is painful — Redis/Celery run in **Linux containers started by the app via Docker SDK** (ADR-015). Remaining friction is Docker Desktop / Engine availability + worker pool mode at v0.2 | First-run onboarding + Settings health probes absorb startup weight; worker pool documented at v0.2; no “app without Redis” path (ADR-007) | **High** — operational cost of the always-on stack, not a soft-degraded mode |
| DD-008 | In-app installer failure modes | Pack installs can fail (network, wheel/platform gaps, version conflicts), partially install, or invalidate running workers | Per-pack status probing, streamed logs retained after failure, one-click retry, "restart workers" state; packs resolve independently so one failure can't corrupt Core | Medium |

## Decisions (ADR log)

### ADR-001: Local-first, single-user app; backend is self-hosted on the same machine (revised 2026-12-03; run-mode primacy 2026-12-04; persistence stack 2026-12-04; **onboarding runtime 2026-12-06**)
- **Status:** Accepted (confirmed intent 2026-12-02; backend revision detailed in ADR-014 after ADR-013; run-mode primacy clarified 2026-12-04; **first-run revised 2026-12-06 — see ADR-015**)
- **Decision:** One Modeloom for one user on one machine; dark theme only. "Local-first" means backend services run **on that same machine** — not "no backend." **Product first-run is an onboarding screen:** Postgres via **BYO connection URL or create-database**; **Redis and Celery workers** are started by the app through the **Docker SDK for Python** (Docker Engine required). Flet web against localhost remains the primary UI mode; Compose may still build/run the **app image** and remains useful for **dev**, but a hand-started full Postgres+Redis+app Compose stack is **not** the sole supported product entry. Native desktop (`flet run`) may be used for spikes/dev against the same localhost services. No third-party cloud, no hosted accounts, no multi-tenancy.
- **Alternatives rejected:** Hosted SaaS / multi-tenant (user data would leave the machine); light/playful consumer styling (user chose dark/pro); desktop-primary distribution (superseded 2026-12-04); compose-only first-run as the only supported entry (superseded 2026-12-06 by ADR-015 onboarding).

### ADR-002: UI-first, execution stubbed behind a service boundary
- **Status:** Accepted
- **Decision:** v0.1 simulates runs via stub services emitting a defined run-event stream (state, log, progress, metric — each with `run_id`). Real executors later implement the same port.
- **Consequences:** (+) engine work never forces UI redesign; workflow validity is testable cheaply. (−) discipline required: stub data must stay consistent across all 7 pages or the illusion (and its validation value) collapses.

### ADR-003: Layered architecture; canonical framework-agnostic graph model at the center
- **Status:** Accepted (target; no code yet)
- **Decision:** Presentation → Application → Domain ← Infrastructure (ports). Domain graph model (nodes/typed ports/edges/subgraph references, JSON-serializable) is the single source of truth that templates, inspector, code preview, and future executors all consume.
- **Alternatives rejected:** Building graphs directly as Flet control trees (simple week 1, fatal at codegen/execution/save-load); per-page ad-hoc state.

### ADR-004: Expandable compound nodes, depth ≤ 2, schema-driven configuration
- **Status:** Accepted (product direction C from idea-refine)
- **Decision:** Compound node = subgraph reference; atomic nodes live inside compounds; expansion is a level swap with breadcrumb. Inspector forms are generated from catalog param schemas; Custom Python is one Advanced node, displayed-not-executed in v0.1.
- **Consequences:** (+) one mechanism serves beginner readability and expert depth; adding nodes is data, not UI work. (−) catalog/schema design becomes a real engineering surface — budget for it; "group into node" user authoring is deferred (roadmap backlog).

### ADR-005: Canvas implementation — InteractiveViewer composition (Accepted 2026-12-04)
- **Status:** **Accepted** (spike Plan 001; web Pass bar in `spikes/canvas/FINDINGS.md`)
- **Context:** Verified on locked `flet==1.1.4`: edges via `flet.canvas` (not `ft.Canvas`); InteractiveViewer pan/zoom; node move via `GestureDetector` pan + Stack `left`/`top` (not `Draggable`); gesture conflict with viewer pan is real but manageable. No community node-editor package.
- **Decision:** **Composition A only** — `InteractiveViewer` wrapping a Stack of node controls + `flet.canvas` edge layer. While a node is dragging, set `InteractiveViewer.pan_enabled=False` so node drag does not pan the viewport; restore on drag end. Edges redraw from graph positions on each pan update (do not rely on `on_transform_changed` at the default 200 ms throttle for edge-follow during node drag). Encapsulate behind a Presentation `CanvasViewport` (A’s API surface for Studio — not a dual-implementation seam).
- **Alternatives rejected:** Composition B (manual pan/zoom) — failed web Pass bar; **no fallback retained** (user direction 2026-12-04). Choosing pre-spike by preference; unvetted community plugin; web-view/canvas-JS embed (breaks pure-Flet premise).

### ADR-006: Persistence — session-only vs local JSON
- **Status:** **Superseded** (ADR-013 chose self-hosted Supabase 2026-12-03; **ADR-014** supersedes that with direct Postgres). Historical note: the JSON-serializable graph (ADR-003) remains the storage format inside Postgres.

### ADR-007: Always-on task plane (Redis + Celery); workers execute from v0.2+ (revised 2026-12-06 — app-managed containers)
- **Status:** Accepted (user direction 2026-12-02; **runtime conditions revised 2026-12-04**; **bring-up revised 2026-12-06** — Redis/workers via Docker SDK per ADR-015; supersedes compose-as-only Redis path)
- **Decision:** All heavy work — training, evaluation, optimization trials, deployment builds — is enqueued as Celery tasks with Redis as broker, result backend, and per-run event channel. Workers are organized by framework queue (`ml`, `dl`, `rl`; DL queue concurrency 1 on GPU machines). Tasks consume the validated graph JSON + `run_id` and emit the ADR-002 run-event stream (state/log/progress/metric) that the v0.1 simulator already uses, so the UI swap is invisible. The UI process never imports sklearn/torch/torchrl; user Custom Python executes only inside a worker, only on explicit Run. Workers re-validate graph JSON before executing (broker content is not trusted input).
- **Conditions (non-negotiable):** (1) **Postgres, Redis, and the Celery client stack are required for a healthy app.** Redis is not optional and not deferred to first Run — if Redis (or Postgres) is down, the app is **unhealthy** and must show guided recovery via **onboarding / Settings health**, not a full explore mode. Celery *workers* still arrive with real execution in v0.2; until then the simulator implements the same port while Redis is kept up by the app. (2) Redis and Celery workers run in **Linux containers started by the app via the Docker SDK** (ADR-015) — do not design a bare-metal Windows Redis path. Worker pool mode inside containers is chosen and documented at v0.2. (3) Worker lifecycle (start/stop/restart-after-install) is app-managed; users never open a terminal to run a worker.
- **Alternatives considered / superseded:** “App fully usable with no Redis until execution” (2026-12-02 condition) — **superseded 2026-12-04**. “User must `docker compose up` Redis/workers” as the product path — **superseded 2026-12-06** (app owns container lifecycle). Plain managed subprocesses (rejected earlier in favor of Celery queue semantics). Ray/Dask (removed — too heavy for solo-local).
- **Consequences:** (+) honest ops model: health banner, app-owned Redis/workers, no fake “works offline from the broker.” (−) Docker Engine first-run weight remains mandatory (DD-007/DD-005); onboarding UX and Dependencies health probes are load-bearing, not optional polish.

### ADR-008: Dependency segmentation into core + named packs
- **Status:** Accepted — **implemented in `modeloom/pyproject.toml` (2026-12-02)**, verdicts in Dependencies above
- **Decision:** Core = `flet`, `flet-charts`, `flet-code-editor`, `flet-web`, `celery`, `redis`, `docker` (Docker SDK for Python — ADR-015), `pydantic`, `python-dotenv`, `networkx`, plus (ADR-014) `alembic`, `sqlmodel`, `psycopg[binary]` (**sole** Postgres driver — `asyncpg` removed in Plan 012). **`supabase` is not Core.** Everything else is an optional pack mirroring the installer UI: `data`, `ml`, `dl`, `rl`, `tuning`, `versioning`, `deploy`, plus an `all` convenience extra. Dev tools (`pytest`, `ruff`) are a dependency-group, never user-installed.
- **Consequences:** (+) first install is small; disk use is honest; pack boundaries force the "which release needs this?" question. (−) pack floors were carried over un-resolution-tested — refreshing `uv.lock` and smoke-testing installs is outstanding work (DD-001).

### ADR-009: One command registry drives toolbar, shortcuts, and right-click menus
- **Status:** Accepted (roadmap E7)
- **Decision:** Every action is a command (id, label, icon, shortcut, target kinds, enablement predicate). Flet's `ContextMenu` (verified API: wraps one content control; `secondary_items` = right-click; `open()` at cursor position) provides the surface; per-target wrappers (canvas, node, row) request freshly built items from Application so enablement is always current. **Web (compose) is the primary target** — the browser's own context menu must be suppressed (`BrowserContextMenu.disable()`) before relying on custom menus.
- **Alternatives rejected:** Per-widget hand-built menus (guaranteed drift from toolbar behavior — the exact inconsistency E7 forbids); a global one-size menu (target-awareness is the feature).

### ADR-010: Analytics charts come from the official `flet-charts` package
- **Status:** Accepted (roadmap E8; package verified official, v1.1.4)
- **Decision:** Experiments dashboard and Home mini-chart are built on `flet-charts`, fed exclusively by the shared run/metric data model. Interactive charting is never hand-rolled on the node canvas, and worker-side plotting (`matplotlib`, `data` pack) is reserved for exported static reports.
- **Consequences:** (+) maintained, themed, interactive charts for near-zero build cost; live DL curves (v0.3) are a data-source change, not a UI rebuild. (−) chart capability ceiling is the package's — accept it; exotic visualizations are out of scope rather than custom-built.

### ADR-011: Dependency packs are installed from inside the app — curated only
- **Status:** Accepted (roadmap E9; UI in v0.1 simulated, real installs from v0.2)
- **Decision:** Settings → Dependencies renders Domain pack definitions that mirror `pyproject.toml` extras 1:1. Installation runs as a streamed `uv pip install` subprocess **in the app process** — never as a Celery task (workers depend on the packs; bootstrap paradox) — with status probing before/after, retained failure logs, and a "restart workers to apply" state. Only curated packs: no arbitrary package names in v1. Redis *server* / workers and Postgres are health-checked and guided (onboarding + Settings); Redis/workers are started via Docker SDK, never pip-installed; Docker Engine is never silently provisioned.
- **Alternatives rejected:** Free-text pip box (arbitrary code execution + unsupportable environments); pre-bundling all frameworks (the 65-dependency install this ADR replaces); external terminal instructions (abandons the beginner the page exists for).

### ADR-012: One changelog, generated locally from Conventional Commits (no CI)
- **Status:** Accepted (2026-12-03)
- **Decision:** Repo-root `CHANGELOG.md` is the project's **only** changelog, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format; `AGENTS.md` and `ROADMAP.md` carry pointers, never their own change logs. Commitizen (dev dependency, config in repo-root `.cz.toml`, template `CHANGELOG.md.j2`) provides the release-please workflow locally with no CI: commits follow Conventional Commits, and `cz bump --changelog` (run from the repo root) computes the SemVer increment (`feat` → minor, `fix`/`perf`/`refactor` → patch, breaking → major, held to minor while `major_version_zero` pre-1.0), updates the version in `.cz.toml` and `modeloom/pyproject.toml`, rewrites `[Unreleased]` into a dated `## [x.y.z] - YYYY-MM-DD` section grouped as Added/Changed/Fixed (+ BREAKING CHANGE), commits, and tags `v<x.y.z>`. Type→section mapping lives in `.cz.toml`; `Deprecated`/`Removed`/`Security` have no conventional type, so they are hand-added to the generated section before pushing. A Commitizen `commit-msg` pre-commit hook is the local substitute for a CI message check.
- **Alternatives rejected:** release-please / semantic-release (GitHub Actions/PR automation — no CI by decision); git-cliff (excellent changelog rendering, but a non-Python binary to install and no version bump/tag); per-document changelogs (the drift this ADR removes).

### ADR-013: Self-hosted Supabase (Docker Compose) is the persistence/backend infrastructure
- **Status:** **Superseded by ADR-014 (2026-12-04)** — user directed a lean Postgres-only persistence stack. Kept for history: had chosen the official self-hosted Supabase compose (PostgREST/Auth/Storage/Kong/Studio) with `supabase-py` and no direct Postgres driver.

### ADR-014: Postgres + Alembic + SQLModel/psycopg is the persistence stack
- **Status:** Accepted (user direction, 2026-12-04; **amended 2026-12-06 Plan 012** — sole sync driver; **amended 2026-12-06** — connection source is onboarding, not compose-only; revises ADR-001, supersedes ADR-006 and ADR-013; pairs with ADR-015)
- **Decision:** Durable metadata lives in **Postgres**. The **product** obtains `DATABASE_URL` from **first-run onboarding**: the user pastes a connection URL **or** creates a database there (roadmap E10). Schema is **SQLModel** table models applied by **hand-written numbered Alembic** revisions (no `--autogenerate`). The persistence adapter, health probes, Alembic, and (v0.2+) Celery workers all use **SQLModel sessions over sync `psycopg`** — **one** Postgres driver, **one** `DATABASE_URL` form: `postgresql+psycopg://…` (no dialect-rewriting helpers; `asyncpg` removed from Core). Views never open drivers directly. `PersistencePort` remains sync; long UI work may use `page.run_thread` at call sites later if needed. A root `Dockerfile` / `docker-compose.yml` remain for **building the app image** and **dev convenience** (Compose may still include Postgres/Redis for developers); they are not the sole supported way end users configure Postgres. Artifacts use local paths / named volumes — **not** the vendored Supabase multi-service stack.
- **Idempotent migrate-on-start:** once a `DATABASE_URL` is configured, the app **always** runs `alembic upgrade head` (or equivalent) before serving. Migrations must remain **idempotent** so re-runs on every restart/redeploy are safe (Alembic version table + revision discipline). Do not rely on a separate one-shot migrate container for normal bring-up.
- **Consequences:** (+) Users can bring an existing Postgres or create one at first run; standard Python migration tooling; one DSN shape end-to-end. (−) No PostgREST/Studio/Auth/Storage out of the box — file/artifact story is path/volume-based; implementers own SQL + Alembic hygiene; sync DB calls must stay short or run off the UI thread; onboarding must own create-database failure modes.
- **Alternatives rejected:** Keep ADR-013 Supabase stack (user rejected for v0.1 persistence); JSON-only files (ADR-006); dual asyncpg + psycopg clients / dual-DSN helpers (dropped in Plan 012); thin async facade over sync sessions (YAGNI — port already sync); compose-bundled Postgres as the only product connection path (superseded by onboarding BYO/create — ADR-015).

### ADR-015: First-run onboarding; Docker SDK manages Redis and workers
- **Status:** Accepted (user direction, 2026-12-06; revises ADR-001 / ADR-007 / ADR-014 bring-up story)
- **Decision:** A **first-run onboarding screen** is the product entry when backend config is missing. (1) **Postgres:** user chooses **bring-your-own connection URL** *or* **create a database** on that screen; the chosen URL is persisted for later launches. (2) **Redis and background workers:** the application starts (and restarts as needed) these containers itself using the **Docker SDK for Python** (`docker` package on Core) against the host Docker Engine — users do not hand-run Redis/worker Compose services as the supported path. (3) Until E10 is implemented, the existing Compose stack remains the **interim** local bring-up for developers; the target end-state is app-owned Redis/workers + onboarding-owned DB connection (Compose kept for app image / optional dev services).
- **Conditions:** Docker Engine must be installed and reachable; missing Engine or failed container start is an unhealthy/recoverable state with guidance — never silent degrade. Multiple additional DB connections (e.g. model stores) may follow later; v0.1 acceptance is one app database + managed Redis/workers.
- **Alternatives rejected:** Compose-only first-run as the permanent product entry; documenting bare-metal Redis on Windows; requiring users to open a terminal to start workers.

## Roadmap Readiness

| Release | Architect verdict | Gates / conditions |
|---------|-------------------|--------------------|
| v0.1.0 UI foundation | **APPROVED_WITH_CHANGES** — ready for implementation planning when gates are scheduled | (1) ADR-005 canvas spike is the first work item, with pass/fail on Quality Attribute "Canvas feel"; (2) persistence decided (ADR-014) — Plan 002 M3 rework to Postgres+Alembic+migrate-on-start is a gated early work package; (3) dependency segmentation **done** (ADR-008) — remaining: refresh `uv.lock` for ADR-014 Core swap + add Docker SDK (ADR-015); (4) E4 template design explicitly resolves DD-004 (how DL loop / RL cycle are drawn) before those templates are built; (5) Flet APIs (incl. `ContextMenu`, `flet-charts`, `flet-code-editor`) re-verified against the project's locked ≥1.1.4 env (DD-002); (6) E7/E8/E9 build only on the command registry (ADR-009), shared run/metric model (ADR-010), and pack definitions (ADR-011) — no parallel one-off implementations; (7) **E10 onboarding** (BYO DB URL or create-database; Docker SDK for Redis/workers) planned and gated before compose-only first-run is retired |
| v0.2.0 sklearn execution | Not ready | Depends on v0.1 exit criteria + E3 schema-honesty review against real sklearn APIs + ADR-007/015 proven (onboarding DB + app-managed Redis/workers healthy; documented container worker pool; restart-after-install lifecycle) |
| v0.3.0 PyTorch | Not ready | DD-004 loop representation proven in v0.1 DL template; live-metric event design extends ADR-002 stream |
| v0.4.0 Versioning/optimization | Not ready | Registry store design (still local-first) is a fresh architecture review at that time |
| v0.5.0 Local deployment | Not ready | Serving stack chosen then, not from today's `pyproject.toml` (ADR-008) |
| v0.6.0 TorchRL | Not ready | Explicitly sequenced last: cycle semantics (DD-004) + DL execution lessons are prerequisites |

## Recommendations (priority order)

1. **Plan E10 onboarding next (ADR-015)** — BYO `DATABASE_URL` or create-database; Core `docker` SDK for Redis/workers; shrink Compose to interim/dev once the screen ships.
2. **Treat the node catalog as a designed API, reviewed like one.** Each compound node's params get a mapping note to the real library call they anticipate; reject cute-but-unexecutable parameters now, while they're free to change.
3. **Smoke-test one pack install (ML) end-to-end.** Segmentation resolves (`uv lock` ✓) but no pack has actually been installed yet; an uninstallable pack on Python 3.14 would quietly undermine the whole installer story (DD-001/DD-008).
4. **Keep stub data boringly consistent.** One seed "project universe" (same dataset/model/run names and IDs on every page) does more for v0.1 credibility than any visual polish.
5. **Canvas Composition A is landed (ADR-005)** — continue Studio polish on `CanvasViewport`; do not reopen Composition B.
