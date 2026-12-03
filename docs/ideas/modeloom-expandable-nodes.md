# Modeloom: The Canvas You Can Open

## Problem Statement

How might we let a solo ML practitioner build ML/DL/RL pipelines by dragging nodes instead of writing boilerplate — readable enough that a beginner follows a 5-node story, deep enough that an expert can unpack any node to its internals — without a real execution engine in v1?

## Recommended Direction

Build a dark, Flet-based, local desktop UI whose signature interaction is the **expandable node**. A pipeline graph defaults to 4–6 compound nodes (Load Data → Preprocess → Train → Evaluate → Deploy) on a freeform canvas. Any compound node can be opened like a folder, drilling into a sub-canvas of atomic nodes (the layers, transforms, or RL components inside), with a persistent breadcrumb to return. Maximum depth: 2 levels. This single mechanism — not a beginner/expert mode toggle — serves both audiences: beginners read the top level, experts unpack it.

Authoring is params-first: nodes are configured through forms in the right inspector, with a **View Python** preview showing the (hand-written, stubbed) code each graph would generate — the trust mechanism for a technical open-source audience. Run/Train/Deploy are simulated with realistic states, logs, and progress. Three starter templates (scikit-learn ML, PyTorch DL, TorchRL RL) load as pre-wired, expandable graphs — starters, not tutorials.

The surrounding platform is balanced in depth: Studio deepest; Home/Projects, Datasets, Experiments/Runs, and Model Registry medium; Deployments and Settings light. Runs attach to Train nodes in the Studio and roll up into Experiments, so the pages feel connected even with stub data.

## Key Assumptions to Validate

- [ ] Users grasp the drill-in node metaphor in seconds — test: watch 3–5 ML practitioners open the PyTorch template's Train node unaided; if they don't find/expand it, the metaphor fails
- [ ] Flet can deliver smooth drag, port-to-port edges, and pan/zoom at ~30 nodes/level — test: a throwaway canvas spike *before* building pages; this gates everything
- [ ] A freeform canvas doesn't overwhelm beginners when they always start from a template — test: template-first vs. blank-canvas first impressions
- [ ] Node parameter forms can map honestly onto real scikit-learn/Torch/TorchRL APIs later — test: schema-review compound nodes against actual library signatures now, while it's cheap
- [ ] A stubbed Graph→Code preview builds "not a toy" credibility — test: README/screenshot reactions from target users

## MVP Scope (v1 — UI only, stubbed)

- **Pages:** Home/Projects (recents, templates, New Project), Studio, Datasets, Experiments/Runs, Model Registry, Deployments, Settings — persistent main navigation
- **Studio:** left searchable node library (curated compound nodes + one Custom Python node under Advanced), center freeform dark canvas (drag nodes, wire typed ports, pan/zoom, select/delete/duplicate), breadcrumb for canvas level, right inspector (params form, View Python, tooltip-rich help), collapsible bottom logs/console, simulated Run/Train/Deploy toolbar actions
- **Nodes:** ~12–18 compound nodes; atomic nodes (~15–20) exist initially only inside the 3 templates; compound nodes visually distinct with a clear expand affordance
- **Templates:** 1× scikit-learn ML, 1× PyTorch DL, 1× TorchRL RL — pre-wired, editable, expandable

## Not Doing (and Why)

- **Real training/deployment/codegen** — engine comes after UI is proven; stub snippets are hand-written per template
- **Guided tours / step-by-step tutorials** — rejected; tooltips + readable top-level graphs carry beginner-friendliness
- **Beginner/Expert mode toggle** — rejected; semantic zoom (expand) replaces it
- **Nesting beyond 2 levels, user-authored compound nodes ("group into node")** — v2 delights; capping depth prevents disorientation and scope blowup
- **A full 200-item atomic node library** — the content-design trap that kills Direction A; atomic set stays template-bounded
- **Cloud, multi-user, real registry storage, light theme** — solo/local/dark is the v1 identity

## Open Questions

- Canvas implementation in Flet: built-in canvas painting for edges + draggable stacked containers for nodes, vs. a community plugin — decided by the perf spike, not by preference
- Persistence: does v1 save/load projects (graph JSON) or is state session-only? (UI flows like Save/Recent depend on it)
- How honestly can the RL template's env↔agent cycle be drawn in a DAG canvas, even expanded? The DL train loop has the same question in miniature
- Minimum window size / responsive behavior for the 3-pane Studio layout
