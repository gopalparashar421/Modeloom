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

RUN uv pip install --system -e . \
    && sed -i 's/\r$//' /entrypoint.sh \
    && chmod +x /entrypoint.sh

ENV PYTHONUNBUFFERED=1
EXPOSE 8550

ENTRYPOINT ["/entrypoint.sh"]
