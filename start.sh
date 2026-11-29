#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Starting Proto-cool Backend (FastAPI on :8000)..."
(
  cd "$ROOT_DIR/backend"
  PYTHONPATH="$ROOT_DIR/backend" "$ROOT_DIR/backend/.venv/bin/uvicorn" app.main:app --host 0.0.0.0 --port 8000
) &
BACK_PID=$!

echo "Starting Proto-cool Frontend (Next.js on :3000)..."
(
  cd "$ROOT_DIR/frontend"
  npm run start -- -p 3000 -H 0.0.0.0
) &
FRONT_PID=$!

trap "kill $BACK_PID $FRONT_PID 2>/dev/null || true" EXIT
wait $BACK_PID $FRONT_PID
