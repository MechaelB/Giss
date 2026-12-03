# syntax=docker/dockerfile:1
FROM python:3.12-slim

ARG INSTALL_DEV=0

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    FILES_DIR=/data/files \
    TILES_DIR=/data/tiles

# Системные библиотеки для WeasyPrint (PDF) и шрифты
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# Непривилегированный пользователь
RUN groupadd --system giss \
    && useradd --system --gid giss --home-dir /app --shell /usr/sbin/nologin giss \
    && mkdir -p /data/files /data/tiles \
    && chown -R giss:giss /data

WORKDIR /app

COPY pyproject.toml ./
COPY giss ./giss
COPY alembic.ini ./
COPY alembic ./alembic
COPY tests ./tests

RUN pip install . \
    && if [ "$INSTALL_DEV" = "1" ]; then pip install ".[dev]"; fi

USER giss

EXPOSE 8000

# 2 воркера uvicorn; миграции применяются отдельно (alembic upgrade head) при старте
CMD ["uvicorn", "giss.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--proxy-headers"]
