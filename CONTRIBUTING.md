# Contributing to Modeloom

Thanks for helping build Modeloom. This guide covers development setup, day-to-day tasks, commit conventions, and releasing. For what the product is, see `README.md`; for product direction see `ROADMAP.md`; for architecture and the decisions you must not silently contradict, see `AGENTS.md`.

## Prerequisites

- **Git**
- **[uv](https://docs.astral.sh/uv/)** — manages the Python environment (`modeloom/.venv`) from the lockfile; you never activate a venv by hand.
- **Python ≥ 3.14** — uv will fetch a suitable interpreter if yours is older.
- **[Task](https://taskfile.dev)** (optional, for the shortcuts below) — install via `winget install Task.Task`, `brew install go-task`, or the install script on taskfile.dev. Every `task` is a thin wrapper, so you can always run the underlying `uv` command from `Taskfile.yml` instead.

## Getting started

From the repo root:

```powershell
task setup   # uv sync (core + dev tools) and install all git hooks
task run     # run the app entrypoint (currently a stub — the v0.1 UI is not built yet)
```

Without Task, the equivalent setup is:

```powershell
uv sync --project modeloom
uv run --project modeloom pre-commit install
uv run --project modeloom pre-commit install --hook-type commit-msg
```

Both pre-commit installs matter: the second one activates the `commit-msg` hook that enforces Conventional Commits (see below). Everything Python runs through `uv run --project modeloom`, so tools always use the locked environment.

## Day-to-day tasks

Run `task` (or `task --list`) for the authoritative list. The ones you will use most:

| Command | What it does |
|---------|--------------|
| `task run` | Run `modeloom/main.py` |
| `task lint` | Ruff check, no fixes |
| `task format` | Ruff check `--fix` + format (config: `modeloom/ruff.toml`) |
| `task test` | `pytest` scoped to `modeloom/` (currently no tests — exit code 5 until the first ones land) |
| `task check` | `lint` + `test` — the local quality gate |
| `task hooks` | Run every pre-commit hook against all files |
| `task build` | Build sdist + wheel into `modeloom/dist/` |
| `task clean` | Remove build artifacts, egg-info, and caches |

Before pushing, `task check` and `task hooks` should both pass. Respect the layering in `AGENTS.md`: the domain layer (graph model, node catalog) imports nothing from Flet or any ML framework, and adding a node type is a catalog/schema change, not view code.

## Commit messages — Conventional Commits (enforced locally)

The changelog and every version bump are derived from commit messages, so this format is load-bearing. Commitizen by itself only *validates* (`cz check`) and *generates* — it cannot stop a bad commit. Enforcement comes from wiring that check into a git hook, which this repo already does: the `commitizen` hook in `.pre-commit-config.yaml` (stages: `[commit-msg]`) is Commitizen's own official pre-commit hook, so no separate tool is needed. It only bites after `task setup`; `git commit --no-verify` bypasses it, and with no CI there is no second line of defence — a non-conventional commit would silently drop out of the changelog. `task check-commits` (or `task check-commits RANGE=origin/main..HEAD`) re-validates a range after the fact.

Types that reach the changelog:

| Commit type | Changelog section | Version effect |
|-------------|-------------------|----------------|
| `feat:` | Added | minor |
| `fix:` | Fixed | patch |
| `perf:`, `refactor:` | Changed | patch |
| `feat!:` / `BREAKING CHANGE:` footer | BREAKING CHANGE | major (minor while pre-1.0) |

`docs:`, `chore:`, `test:`, `ci:`, `style:`, `build:` are valid commits but intentionally produce no changelog entry. `Deprecated`, `Removed`, and `Security` have no conventional type — add those entries by hand during a release (step 3 below). Keep PRs focused, and expect every commit in them to follow this format.

## Changelog

`CHANGELOG.md` at the repo root is the project's **only** changelog, in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format. Do not add change logs to `README.md`, `ROADMAP.md`, `AGENTS.md`, or anywhere else — those documents point here. Day to day you don't edit it by hand: `[Unreleased]` is generated from commits at release time (config: `.cz.toml`, heading template: `CHANGELOG.md.j2`).

## Releasing (maintainers)

Releases are cut locally with [Commitizen](https://commitizen-tools.github.io/commitizen/) — the release-please workflow (version bump + changelog + tag from commit history) with **no CI**. Always run `cz` from the repo root (or use the Task shortcuts).

**1. Preview, then release.**

```powershell
task release-dry   # = cz bump --dry-run --yes --changelog
task release       # = cz bump --changelog --yes : bump, changelog, bump commit, tag v<x.y.z>
```

For the first release only, the version is already `0.1.0` but untagged, and `bump` always increments — so generate the `0.1.0` section instead, review/edit it (generation replaces the hand-written `[Unreleased]` notes), commit, and tag by hand:

```powershell
uv run --project modeloom cz changelog --incremental --unreleased-version v0.1.0
git add CHANGELOG.md
git commit -m "chore(release): changelog for v0.1.0"
git tag v0.1.0
```

**2. Before pushing:** `bump` turns `[Unreleased]` into the dated release section and creates the bump commit + tag locally. If the release needs hand-written `Deprecated`/`Removed`/`Security` entries, edit that section in `CHANGELOG.md`, stage it and fold it into the bump commit (`git commit --amend --no-edit`), re-create the tag on the amended commit (`git tag -f v<x.y.z>`), add a fresh empty `## [Unreleased]` section in a follow-up commit (e.g. `docs: start next unreleased section`), then `git push --follow-tags`.
