#!/bin/sh
set -eu

mkdir -p "${STORAGE_DIR:-/app/storage}/samples" "${STORAGE_DIR:-/app/storage}/uploads"

echo "[entrypoint] Running Alembic migrations..."
alembic upgrade head

echo "[entrypoint] Running idempotent baseline seeder..."
python -m app.seed.seed_data

PORT_TO_BIND="${PORT:-8000}"
echo "[entrypoint] Starting Uvicorn server on 0.0.0.0:${PORT_TO_BIND}..."
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT_TO_BIND}"
