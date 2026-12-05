# syntax=docker/dockerfile:1
# Modeloom Flet web app — multi-stage build (ADR-001 / ADR-014).
#   docker compose build                  → prod (default last stage)
#   compose.dev sets target: dev          → Flutter / flet debug tooling

# ─── Stage 1: base ────────────────────────────────────────────────────────────
FROM python:3.14-slim AS base

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        libpq5 \
        curl \
        ca-certificates

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# ─── Stage 2: builder (Core deps via uv sync) ─────────────────────────────────
FROM base AS builder

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        git \
        libpq-dev

COPY --from=ghcr.io/astral-sh/uv:0.12.23 /uv /uvx /bin/

ARG UV_HTTP_TIMEOUT=300
ENV UV_HTTP_TIMEOUT=${UV_HTTP_TIMEOUT} \
    UV_LINK_MODE=copy \
    UV_CONCURRENT_DOWNLOADS=4 \
    UV_NO_EDITABLE=1

# Manifests only — third-party deps stay cached when app source changes
COPY modeloom/pyproject.toml modeloom/uv.lock modeloom/README.md modeloom/.python-version ./

RUN --mount=type=cache,id=modeloom-uv-cache,target=/root/.cache/uv,sharing=locked \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    uv sync --frozen --no-dev --no-install-project

# Local package — install modeloom into /opt/venv (non-editable)
COPY modeloom/src ./src
COPY modeloom/main.py ./main.py
RUN --mount=type=cache,id=modeloom-uv-cache,target=/root/.cache/uv,sharing=locked \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    uv sync --frozen --no-dev

# ─── Stage 3: dev (flet debug / hot-reload web) ───────────────────────────────
FROM base AS dev

RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        git \
        curl \
        unzip \
        xz-utils \
        zip \
        clang \
        cmake \
        ninja-build \
        pkg-config \
        libgtk-3-dev \
        liblzma-dev \
        libglu1-mesa \
        xvfb \
        xauth \
        socat

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app/src" \
    FLET_LOG_LEVEL=INFO

COPY docker/entrypoint.sh /entrypoint.sh
COPY docker/entrypoint_dev.sh /entrypoint_dev.sh
COPY docker/frontend_dev.py /frontend_dev.py
RUN sed -i 's/\r$//' /entrypoint.sh /entrypoint_dev.sh \
    && chmod +x /entrypoint.sh /entrypoint_dev.sh

# Source is bind-mounted in compose.dev; bake tree so the image boots without mounts
COPY modeloom/pyproject.toml modeloom/uv.lock modeloom/README.md modeloom/.python-version ./
COPY modeloom/src ./src
COPY modeloom/main.py ./main.py
COPY modeloom/alembic.ini ./alembic.ini
COPY modeloom/alembic ./alembic

EXPOSE 8550 9100 8181 8182

ENTRYPOINT ["/entrypoint_dev.sh"]

# ─── Stage 4: prod ────────────────────────────────────────────────────────────
FROM base AS prod

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app/src" \
    FLET_LOG_LEVEL=INFO

COPY docker/entrypoint.sh /entrypoint.sh
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh

COPY modeloom/src ./src
COPY modeloom/main.py ./main.py
COPY modeloom/alembic.ini ./alembic.ini
COPY modeloom/alembic ./alembic

EXPOSE 8550

ENTRYPOINT ["/entrypoint.sh"]
