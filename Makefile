# Modeloom — development & build shortcuts.
# Run from the repo root. Every Python tool runs through the modeloom
# project's locked environment (`uv run --project modeloom`), so a plain
# `make <target>` is all a contributor needs after `make setup`.
# Windows: GNU Make is available via Git Bash / GnuWin32; recipes avoid
# shell-specific syntax so they work under both sh and cmd.

PROJECT_DIR := modeloom
RUN         := uv run --project $(PROJECT_DIR)
APP_ENTRY   := $(PROJECT_DIR)/main.py
# Commit range checked by `make check-commits` (override: RANGE=origin/main..HEAD)
RANGE       ?= HEAD~1..HEAD
# Desktop platform for `make build-app` (windows, macos, linux, web, ...)
FLET_PLATFORM ?= windows

.DEFAULT_GOAL := help

.PHONY: help setup sync install-hooks run lint format test check hooks \
        check-commits build build-app clean version changelog \
        release-dry release

help: ## Show this help
	@echo Modeloom — available targets:
	@echo   make setup          Install deps (uv sync) + all git hooks
	@echo   make run            Run the app entrypoint ($(APP_ENTRY))
	@echo   make lint           Ruff lint (no fixes)
	@echo   make format         Ruff lint --fix + format
	@echo   make test           Run pytest (no tests exist yet)
	@echo   make check          lint + test
	@echo   make hooks          Run every pre-commit hook on all files
	@echo   make check-commits  Validate commit messages in RANGE ($(RANGE))
	@echo   make build          Build sdist + wheel into $(PROJECT_DIR)/dist
	@echo   make build-app      Package the desktop app with flet build (future)
	@echo   make clean          Remove build artifacts and caches
	@echo   make version        Show the current project version
	@echo   make changelog      Preview the unreleased changelog section
	@echo   make release-dry    Preview next version + release notes
	@echo   make release        Bump version, update CHANGELOG.md, commit + tag

# ---------------------------------------------------------------------------
# Development
# ---------------------------------------------------------------------------

setup: sync install-hooks ## First-time setup: dependencies + git hooks

sync: ## Install/update the locked environment (incl. dev tools)
	uv sync --project $(PROJECT_DIR)

install-hooks: ## Install pre-commit hooks, incl. the commit-msg validator
	$(RUN) pre-commit install
	$(RUN) pre-commit install --hook-type commit-msg

run: ## Run the app (currently the stub entrypoint)
	$(RUN) python $(APP_ENTRY)

lint: ## Lint with Ruff (check only)
	$(RUN) ruff check $(PROJECT_DIR)

format: ## Auto-fix lint and format with Ruff
	$(RUN) ruff check --fix $(PROJECT_DIR)
	$(RUN) ruff format $(PROJECT_DIR)

test: ## Run the test suite (scoped to the project; exits 5 until tests exist)
	$(RUN) pytest $(PROJECT_DIR)

check: lint test ## Quality gate: lint, then tests

hooks: ## Run all pre-commit hooks against every file
	$(RUN) pre-commit run --all-files

check-commits: ## Validate Conventional Commits in RANGE (default: last commit)
	$(RUN) cz check --rev-range $(RANGE)

# ---------------------------------------------------------------------------
# Building
# ---------------------------------------------------------------------------

build: ## Build sdist + wheel into $(PROJECT_DIR)/dist
	uv build --project $(PROJECT_DIR)

build-app: ## Package the Flet desktop app (needs a Flet app + Flutter SDK)
	cd $(PROJECT_DIR) && uv run flet build $(FLET_PLATFORM)

clean: ## Remove build artifacts, egg-info, and tool caches
	$(RUN) python -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in map(pathlib.Path, ['$(PROJECT_DIR)/dist', '$(PROJECT_DIR)/build', '$(PROJECT_DIR)/modeloom.egg-info', 'dist', 'build', '.pytest_cache', '$(PROJECT_DIR)/.ruff_cache'])]"

# ---------------------------------------------------------------------------
# Releasing (Commitizen, no CI — see CONTRIBUTING.md -> Releasing)
# ---------------------------------------------------------------------------

version: ## Show project version (and the Commitizen version managing it)
	$(RUN) cz version
	$(RUN) cz version --project

changelog: ## Preview what would go into [Unreleased] from commits so far
	$(RUN) cz changelog --dry-run

release-dry: ## Preview the next version and its release notes, change nothing
	$(RUN) cz bump --dry-run --yes --changelog

release: ## Bump version, regenerate CHANGELOG.md, create bump commit + tag
	$(RUN) cz bump --changelog --yes
