# Modeloom — Product Roadmap

## Vision

A solo ML practitioner can go from an idea to a trained, deployed model by composing a visual pipeline — instead of re-writing the same boilerplate in notebooks and scripts — and a beginner can follow what the pipeline does just by looking at it.

Modeloom is a local-first, open-source [Flet](http://flet.dev/) application. Its signature idea is the **expandable node**: pipelines read as 4–6 compound nodes, and any compound node can be opened to reveal the atomic steps inside.

### Master Product Objective

> A solo, technical ML practitioner can build, train, optimize, version, and deploy ML/DL/RL models visually — from scratch to deployment — in one local tool, without giving up the ability to see and trust the Python underneath.

*(User-owned. Changes only at the user's direction.)*

### Success looks like (product-level)

- A new user opens a starter template and can explain what the pipeline does without reading documentation.
- A practitioner returns to Modeloom for their next model instead of starting a new notebook from scratch.
- The GitHub README screenshot alone communicates "serious tool, not a toy."

### Product constraints (all releases until revisited)

- Solo/local use first; open-source audience of technical ML practitioners. No multi-user, no third-party cloud. Data never leaves the user's machine.
- **First-run onboarding owns backend bring-up:** the app uses the **Docker SDK for Python** to start its own **Redis** and **background workers**. For Postgres, the user either pastes a **connection URL** or **creates a database** during onboarding — not a mandatory hand-started full Compose stack. See AGENTS.md ADR-001 / ADR-007 / ADR-014 / ADR-015.
- UI before engine: prove look, feel, and canvas interaction before real execution exists.
- Beginner-friendliness comes from guidance (tooltips, readable graphs, starter templates, first-run onboarding), not from hiding depth.
- Saying no, permanently until user revisits: guided step-by-step tours, beginner/expert mode toggle, nesting deeper than 2 levels, light theme.

---

> **Changes:** this roadmap has no change log of its own. All notable changes live in the repo-root [`CHANGELOG.md`](CHANGELOG.md), the project's only changelog.

---

## Releases

Target dates are intentionally **TBD — user sets dates**. Sequence is by dependency and risk, not calendar.

### v0.1.0 — "The Canvas You Can Open" (UI foundation, fully stubbed)

**Theme:** Prove the product's look, page structure, and signature canvas interaction with simulated behavior. Nothing executes.

| ID | Epic | Priority | Status |
|----|------|----------|--------|
| E1 | A welcoming front door | Must | Proposed |
| E10 | First-run onboarding (DB + app-managed Redis/workers) | Must | Proposed |
| E2 | The expandable canvas (Studio) | Must | Proposed |
| E3 | Configuring nodes without code | Must | Proposed |
| E4 | Three starter templates (ML / DL / RL) | Must | Proposed |
| E5 | One connected platform, not seven mockups | Must | Proposed |
| E6 | A run that *feels* real (simulated) | Should | Proposed |
| E7 | Right-click, everywhere it should be | Must | Proposed |
| E8 | Analytics dashboard (flet-charts) | Must | Proposed |
| E9 | Install only what you use (dependency packs) | Should | Proposed |

**E1 — A welcoming front door**
- User story: As a solo practitioner opening Modeloom, I land on a home that shows my recent projects, offers me a starter template, or lets me start blank — so I never stare at an empty canvas wondering what's next.
- Business value: First impression decides whether GitHub visitors become users; template-first entry is the beginner strategy.
- Dependencies: E10 (onboarding completed or skipped only when backend is already configured).
- Acceptance: A first-time user reaches an editable, pre-wired pipeline in ≤2 clicks after setup; every entry route (recent / template / blank) is visibly present and functional as UI.
- Constraints: Dark pro visual language from day one; Home is not a substitute for first-run backend setup.

**E10 — First-run onboarding (DB + app-managed Redis/workers)**
- User story: As a first-time user, I complete an onboarding screen that connects Modeloom to Postgres (I paste my own connection URL **or** create a database there) and lets the app bring up Redis and background workers itself — so I can reach Home without hand-assembling a multi-service stack in a terminal.
- Business value: Removes the #1 open-source friction (Docker Compose as a ritual); matches "local-first" with app-owned ops instead of documenting ops.
- Dependencies: Docker Engine available on the machine (Docker Desktop / equivalent); Postgres reachable once the user chooses URL or create-database.
- Acceptance: First launch with no saved config shows onboarding before Home; user can finish via **bring-your-own `DATABASE_URL`** *or* **create a database**; on success the app starts Redis and workers via the **Docker SDK for Python** and persists the chosen DB connection for later launches; failure states explain what blocked bring-up (Docker down, bad URL, create failed) with a clear retry path — not a silent "explore anyway" mode.
- Constraints: Onboarding is setup, not a product tour; Redis and workers are app-managed (not user-piped); multi-DB / extra model-store URLs may extend later but v0.1 acceptance is one working app database + managed Redis/workers.

**E2 — The expandable canvas (Studio)**
- User story: As a practitioner, I arrange nodes freely on a canvas, wire outputs to inputs, and open any compound node to see/edit its atomic steps inside — so a pipeline is readable at a glance and deep when I need depth.
- Business value: This is the product. If drill-in doesn't feel instantly natural, Modeloom has no differentiator.
- Dependencies: E1 (entry), E3 (selection/inspection).
- Acceptance: Drag, connect, pan/zoom, select/delete/duplicate all feel direct (no visible lag at ~30 nodes in a level); a user expands a compound node and returns via breadcrumb without getting lost; depth never exceeds 2 levels.
- Constraints: Freeform canvas (not stage-constrained); compound vs atomic nodes are visually distinguishable.

**E3 — Configuring nodes without code**
- User story: As a practitioner, I select a node and configure it through labeled, tooltip-guided parameters — and can peek at the Python it represents — so I trust what the graph will do without writing code.
- Business value: Params-first authoring is the beginner promise; the Python preview is the expert trust mechanism.
- Dependencies: E2.
- Acceptance: Every node in the templates is fully describable via its parameter form; tooltips/help exist for every parameter; each template graph has a corresponding Python preview.
- Constraints: Custom Python node exists but is an Advanced escape hatch, not the main path; parameter shapes must honestly anticipate real scikit-learn/Torch/TorchRL APIs (validated in architecture, see AGENTS.md).

**E4 — Three starter templates (ML / DL / RL)**
- User story: As a newcomer, I load the scikit-learn, PyTorch, or TorchRL starter and immediately see a complete, editable example of that discipline — so I learn Modeloom's shape from finished work, not lessons.
- Business value: Templates carry onboarding (tours were rejected); they are also the demo/README assets.
- Dependencies: E2, E3.
- Acceptance: Each template loads pre-wired and expandable; each is discipline-honest (nothing drawn that the framework doesn't actually do — RL's env↔agent cycle needs an honest representation, see Open Questions in the idea doc).
- Constraints: Starters only — no walkthrough overlays.

**E5 — One connected platform, not seven mockups**
- User story: As a solo user, I can visit Datasets, Experiments/Runs, Model Registry, Deployments, and Settings and see a coherent picture of *the same* project — so the app feels like an MLOps platform, not a canvas demo.
- Business value: Balanced depth (Studio deepest, supporting pages medium/light) is what makes screenshots and first sessions feel complete.
- Dependencies: E1, E4 (template content seeds the story).
- Acceptance: Stub content is mutually consistent (same project/dataset/model names across pages); navigation is persistent; no page is an empty placeholder.
- Constraints: Execution data is stub/simulated in v0.1 (no training runs), but the persistence foundation is real: projects are saved/loaded through the onboarding-configured Postgres backend (ADR-014 / E10) so Home/Recents survive restarts; seeded demo content and real user projects are visibly distinguishable.

**E6 — A run that *feels* real (simulated)**
- User story: As a practitioner, I press Run/Train and see believable states, progress, logs, and resulting run entries — so I can judge whether this workflow would work for me before the engine exists.
- Business value: Validates the end-to-end loop story (Studio → Experiments) cheaply; surfaces workflow misunderstandings early.
- Dependencies: E2, E5.
- Acceptance: Simulated runs produce consistent artifacts across Studio logs and Experiments pages; failure/cancel states are represented, not only success. Run states mirror the real background-task lifecycle (queued → running → succeeded/failed/cancelled) so v0.2's Celery execution slots in without changing what users see.
- Constraints: Clearly simulated behavior — no pretense of real execution.

**E7 — Right-click, everywhere it should be**
- User story: As a practitioner working at speed, I right-click a node, an edge, empty canvas, or a row in any list and get the actions that make sense *there* — so the app rewards expertise instead of forcing me through toolbars and panels.
- Business value: Context menus are the difference between a demo and a tool people live in; they also surface capabilities beginners would never discover in menus.
- Dependencies: E2 (canvas targets), E5 (list/table targets).
- Acceptance: Menus exist and are target-aware on — canvas background (add node, paste, zoom/fit, undo/redo), node (expand/open, duplicate, rename, view Python, run-from-here (simulated), enable/disable, delete), edge (delete), port (disconnect all), and rows/cards on Home, Datasets, Experiments, Model Registry, and Deployments (open, rename, duplicate, delete, copy ID/path where sensible). Every menu action shows its keyboard shortcut if one exists; unavailable actions appear disabled with a reason, never silently missing. (`insert node on edge` deferred to v0.1.1.)
- Constraints: v0.1 actions perform their UI effect where it's cheap (delete/duplicate/rename in session) and simulate otherwise; menu content must exactly mirror toolbar/inspector actions — same labels, same shortcuts, no menu-only mystery features.

**E8 — Analytics dashboard (flet-charts)**
- User story: As a practitioner, I open Experiments and *see* my work — training curves, metric comparisons across runs, and a project overview — as interactive charts, so judging progress is visual, not table-reading.
- Business value: The analytics surface is what users screenshot and what makes stub data feel like insight; from v0.3 it becomes the live training view.
- Dependencies: E5, E6 (runs produce the data being charted).
- Acceptance: Experiments includes a dashboard built on the official `flet-charts` package (line/bar/pie as appropriate): loss/metric curves for a selected run, a multi-run comparison chart, and run-status/summary visuals; Home shows at most a small recent-activity chart. Charts are interactive (hover values, legend toggling where the package supports it) and themed to the dark UI — no default-styled widgets.
- Constraints: v0.1 charts render curated stub series; chart data flows through the same run/metric data model real execution will feed later, so no chart is throwaway.

**E9 — Install only what you use (dependency packs)**
- User story: As a solo user, I install Modeloom lean, then open **Settings → Dependencies** and install just the framework packs I need (ML, DL, RL, Tuning, Versioning, Deploy) with visible progress — so I'm not downloading gigabytes for frameworks I'll never touch.
- Business value: This is the open-source install story: tiny first download, honest disk usage, and a setup flow a beginner can complete without a terminal.
- Dependencies: E5 (Settings host page). Pack definitions come from the grouped optional dependencies in `modeloom/pyproject.toml` (see AGENTS.md → Dependency Decisions).
- Acceptance (v0.1 UI): The Dependencies page lists every pack with description, approx. size, installed/missing status, and Install/Upgrade/Remove actions with simulated progress + log output; Core (all always-installed Core deps from `pyproject.toml`: Flet stack, Celery, Redis client, Docker SDK client, `alembic`, `sqlmodel`, `psycopg[binary]`, `pydantic`, `python-dotenv`, `networkx`) is shown as always-installed and non-removable; Redis *server* / workers health reflects **app-managed containers** (E10 / ADR-007), and Postgres health reflects the **onboarding-chosen connection** — never disguised as pip installs. Real pack installation lands with real execution in v0.2.
- Constraints: Only curated packs from the project's own dependency groups — no free-text "install any package" box in v1 (arbitrary installs are a security and support trap; revisit later with explicit warnings). Installing must never block or freeze the UI.

**Exit criteria for v0.1:** A user who has never seen Modeloom can complete onboarding (BYO DB URL or create-database; Redis/workers brought up by the app), open a template, restyle/rearrange its pipeline, expand a node, change parameters, simulate a run, and find the resulting run — unaided.

---

### v0.2.0 — "First Real Model" (scikit-learn execution)

**Theme:** Prove the graph is real by executing exactly one discipline end-to-end. Scikit-learn first because a tabular ML pipeline is the most honest fit for a node DAG.

Epics (outcome form; detailed stories at planning time):
- **Real ML run:** As a practitioner, I run the scikit-learn template on my own CSV and get a genuinely trained model with real metrics — so the canvas stops being a mockup.
- **Real data in:** As a user, my datasets are actual local files the pipeline reads, previewable in Datasets.
- **Real runs recorded:** As a user, every run's parameters, metrics, and logs persist locally and are comparable in Experiments.
- **Saved model out:** As a user, a trained model lands in the Model Registry as a real local artifact I can reload.

New in this release:
- **Background execution (Celery + Redis):** Heavy work (training, evaluation, optimization trials, deployment builds) runs as background tasks, never in the UI. The app queues a run, the UI stays fully usable, and progress/logs stream back live; a run can be cancelled from Studio or Experiments. The user story: "I start training, keep editing my next pipeline, and get told when it's done." Redis and workers are **app-started via the Docker SDK** after onboarding (E10); Postgres comes from the user's onboarding choice (BYO URL or create-database). If Redis/workers/DB are down, the app is unhealthy and guides recovery through onboarding/Settings health — not a bare `docker compose up` ritual as the only path (ADR-007).
- **Real dependency installation:** Settings → Dependencies (E9) actually installs/upgrades/removes the curated packs, with streamed logs, so the ML pack needed here can be fetched from inside the app.

Acceptance (release-level): The v0.1 scikit-learn starter, pointed at a user CSV, trains and registers a model with no code written by the user; re-running with different params produces a second, distinguishable run; closing/reopening the pipeline view mid-run loses neither the run nor its progress.

Dependencies: v0.1 canvas + node parameter integrity (E3 constraint). Sequencing note: this release validates the graph→execution mapping before DL/RL complexity is allowed in.

### v0.3.0 — "Deep Learning, Visually" (PyTorch execution)

**Theme:** Real PyTorch training from the DL starter; training-loop honesty (epochs, batches, device) represented in the expanded Train node.

Outcome epics: real DL training with live metrics; GPU/device awareness for the solo user's own machine; DL model artifacts into the same registry.

Acceptance: The PyTorch starter trains a real model on a real dataset with live-updating metrics in the UI, and the UI stays responsive throughout (background tasks per v0.2; DL jobs route to a GPU-capable queue so a long training never blocks lighter ML tasks). The E8 analytics dashboard renders the live training curves as they arrive — same charts, now real.

### v0.4.0 — "Versioned & Tuned" (registry depth + optimization)

**Theme:** Make iteration trustworthy: real model/dataset versioning, lineage from run → model, and hyperparameter optimization (the roadmap home for the optimization promise in the Master Objective).

Outcome epics: compare and promote model versions; launch an optimization sweep over node parameters and see trials as runs; reproduce any past run exactly (same data version, params, code preview).

Acceptance: A user can answer "which run produced this model, with what data and params?" from the UI alone, and run a parameter sweep without leaving the canvas.

### v0.5.0 — "Deployed" (local deployment)

**Theme:** Close the scratch-to-deployment story for one user on one machine: serve a registered model locally and see it work.

Outcome epics: one-click local serving of a registered model; a test/prediction surface in Deployments; deployment status/logs consistent with the rest of the platform.

Acceptance: A model trained in Modeloom answers a real prediction request from outside the app (e.g., curl) while its deployment page reflects the running state.

### v0.6.0 — "Reinforcement Learning" (TorchRL execution)

**Theme:** Real RL, sequenced late *because it is the hardest fit*: RL is a loop, not a DAG. Sequenced after DL so loop-representation questions are answered with execution experience, not speculation.

Outcome epics: train a TorchRL agent from the RL starter; reward/episode curves as first-class run metrics; environments selectable via the same params-first pattern.

Acceptance: The TorchRL starter trains on a standard environment with live reward curves, represented honestly (no fake linear pipeline).

### Later / unsequenced (candidates, not commitments)

- **Multiple database connections** — beyond the single app DB from E10, allow additional connection URLs (e.g. for model/artifact stores) managed from Settings. Depends on E10 shipping first.
- **Author your own compound nodes** ("group into node") — the v2 delight deferred from v0.1.
- **In-app AI assistant (BYO OpenAI-compatible)** — Top-right chat entry; Settings holds API base URL + provider/key for any OpenAI-compatible endpoint. If unset, chat shows a clear setup message and a button to Settings. Local-first: keys stay on-machine; no Modeloom-hosted LLM. Schedule after Settings host (E5/E9) exists; do not block canvas polish.
- **Project docs site (Docusaurus)** — Separate docs/tutorials site for the application (not in-app tours — those stay rejected). Can proceed in parallel with app plans; no runtime dependency on the Flet process.
- **Time-series & sequence modelling** — the first of the future framework packs (user priority, ahead of GNN): sktime/arch/tsfel plus Hidden Markov Models via the project's own [hmmlearn fork](https://github.com/gopalparashar421/hmmlearn). Likely a template family + node set on the main canvas, sequenced after the big-three execution releases prove the model.
- **Probability & Simulation — its own page** — Monte Carlo simulation and Bayesian modelling (PyMC + ArviZ) as a dedicated page alongside Studio/Experiments/etc., *not* nodes on the ML canvas: define distributions/priors, run simulations in background workers (numba-accelerated where custom kernels need it), explore posterior/scenario charts. Deliberately separate because the workflow (distributions, sampling, diagnostics) shares almost nothing with pipeline wiring.
- **Graph neural networks** (DGL) — wanted, explicitly after time-series; adoption gated on DGL/Torch/Python-version compatibility.
- **Framework breadth beyond the big three** (more libraries as node packs) — only if the big three prove the model.
- **Community node packs / ecosystem** — if open-source adoption materializes; not before core execution is real.
- **Notebook/script export as a deliverable** — if Graph→Code preview demand proves users want code out, not just code visible.

---

## Backlog (unscheduled, value-ordered)

1. Custom Python node graduating from escape hatch to a safe, supported authoring path (needs the execution/security architecture from AGENTS.md first).
2. Deeper atomic node coverage inside templates, driven by what users actually expand.
3. Deployment beyond local serving (packaging/export of a deployable artifact) — form TBD by v0.5 learnings.
4. Project portability (share a Modeloom project as a file another solo user can open) — open-source community enabler.
5. Accessibility and keyboard-first canvas operation (cut/copy/paste, duplicate, Tab focus, multi-select, Delete) — owned by E7 / Plan 008 once Studio selection is stable; not a separate product mode.

**Explicitly not backlog (rejected in discovery, do not resurrect silently):** guided tours, beginner/expert mode toggle, >2-level nesting, cloud/multi-user, light theme.

---

## Current Release

**Working release:** v0.1.0 — "The Canvas You Can Open"

| Workstream | Status | Notes |
|------------|--------|-------|
| E1–E9 + E10 (v0.1 UI) | In progress | Plans 002–004 foundation/studio/inspector landed; Plan 011/012 in flight; **E10 onboarding** (BYO DB URL or create-database; Docker SDK for Redis/workers) is now Must for v0.1 — plan next |
| Plan 011 | Active | Phase A: URL nav, health icon, node offset, library groups, menu stubs → **user test** → Phase B: `flet-shadcn-ui` |
| Plan 012 | In Progress | Drop asyncpg; single psycopg + SQLModel ORM path (revises ADR-014 dual-driver) |
| E10 onboarding | Proposed | First-run screen + app-managed Redis/workers; supersedes compose-only first-run as product entry |
| E7 / Plan 008 | Queued after 011 | Context menus + keyboard/multi-select |
| AI chat / Docusaurus | Later | See Later epics; AI after Settings host |

---

## Roadmap Readiness

This roadmap is WHAT/WHY only. HOW lives in `AGENTS.md`; each epic is broken into implementation work when its release is scheduled. No epic is ready to build until its architecture conditions (AGENTS.md → Roadmap Readiness) are satisfied.
