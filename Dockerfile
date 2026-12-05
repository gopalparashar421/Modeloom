# Modeloom Flet web app — primary product runtime (ADR-001 / ADR-014).
FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY modeloom/pyproject.toml modeloom/README.md ./
COPY modeloom/src ./src
COPY modeloom/main.py ./main.py
COPY modeloom/alembic.ini ./alembic.ini
COPY modeloom/alembic ./alembic
COPY docker/entrypoint.sh /entrypoint.sh
COPY docker/entrypoint_dev.sh /entrypoint_dev.sh
COPY docker/frontend_dev.py /frontend_dev.py

RUN uv pip install --system -e . \
    && sed -i 's/\r$//' /entrypoint.sh /entrypoint_dev.sh \
    && chmod +x /entrypoint.sh /entrypoint_dev.sh

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLET_LOG_LEVEL=INFO
EXPOSE 8550

ENTRYPOINT ["/entrypoint.sh"]
