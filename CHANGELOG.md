# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

This is the project's only changelog. `AGENTS.md` and `ROADMAP.md` do not keep
their own change logs; they point here. Entries are generated from
[Conventional Commits](https://www.conventionalcommits.org/) by Commitizen —
see "Releasing" in `CONTRIBUTING.md`.

## [Unreleased]

### Added

- First-run onboarding direction (roadmap E10 / ADR-015): BYO Postgres
  connection URL or create-database; app-managed Redis and workers via the
  Docker SDK for Python (Compose remains interim for developers).
- Project foundation: product roadmap (`ROADMAP.md`) and architecture
  (`AGENTS.md`) for a local-first, visual ML/DL/RL pipeline app built with
  Flet — expandable compound nodes (depth ≤ 2), a schema-driven node catalog,
  and three starter templates (scikit-learn, PyTorch, TorchRL).
- Background execution design: Celery workers over Redis from v0.2, behind the
  same run-event port the v0.1 simulator uses, with the UI process never
  importing ML frameworks.
- Segmented dependencies in `modeloom/pyproject.toml`: a lean core
  (Flet stack, Celery, Redis client) plus installable packs
  (`data`, `ml`, `dl`, `rl`, `tuning`, `versioning`, `deploy`), mirrored by
  the in-app dependency installer.
- Command registry, right-click context menus, `flet-charts` analytics, and
  the curated dependency installer added to the v0.1 scope.
