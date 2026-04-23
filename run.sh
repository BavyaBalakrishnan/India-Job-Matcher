#!/usr/bin/env bash
# ------------------------------------------------------------
# Starts the FastAPI backend and the Vite frontend together
# Usage:  ./run.sh
# Press Ctrl+C to stop both servers
# ------------------------------------------------------------
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cleanup() {
  echo ""
  echo "🛑  Stopping servers..."
  kill 0
}
trap cleanup EXIT INT TERM

# ---------- Backend ----------
echo "🐍  Starting backend on http://localhost:8000"
cd "$ROOT_DIR/backend"
# shellcheck disable=SC1091
source venv/bin/activate
uvicorn main:app --reload --port 8000 &

# ---------- Frontend ----------
echo "⚛️   Starting frontend on http://localhost:5173"
cd "$ROOT_DIR/frontend"
npm run dev &

wait
