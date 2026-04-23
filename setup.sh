#!/usr/bin/env bash
# ------------------------------------------------------------
# One-shot setup script for the Job Recommender app
# Installs backend (Python) + frontend (Node) dependencies
# Usage:  ./setup.sh
# ------------------------------------------------------------
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo ""
echo "🚀  Setting up Job Recommender App"
echo "📂  Project root: $ROOT_DIR"
echo ""

# ---------- Backend ----------
echo "🐍  [1/3] Setting up Python backend..."
cd "$ROOT_DIR/backend"

if [ ! -d "venv" ]; then
  echo "    → Creating virtual environment (venv)"
  python3 -m venv venv
fi

# shellcheck disable=SC1091
source venv/bin/activate
echo "    → Upgrading pip"
pip install --upgrade pip >/dev/null
echo "    → Installing requirements.txt"
pip install -r requirements.txt
deactivate

# ---------- .env ----------
echo ""
echo "🔐  [2/3] Checking .env file..."
if [ ! -f "$ROOT_DIR/backend/.env" ]; then
  if [ -f "$ROOT_DIR/.env.example" ]; then
    cp "$ROOT_DIR/.env.example" "$ROOT_DIR/backend/.env"
    echo "    → Created backend/.env from .env.example"
    echo "    ⚠️  Edit backend/.env and add your API keys!"
  else
    echo "    ⚠️  No .env.example found — create backend/.env manually."
  fi
else
  echo "    ✓ backend/.env already exists"
fi

# ---------- Frontend ----------
echo ""
echo "⚛️   [3/3] Setting up React frontend..."
cd "$ROOT_DIR/frontend"

if command -v npm >/dev/null 2>&1; then
  npm install
else
  echo "    ❌ npm not found. Please install Node.js (https://nodejs.org)"
  exit 1
fi

echo ""
echo "✅  Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit  backend/.env  and add your GEMINI_API_KEY + RAPIDAPI_KEY"
echo "  2. Run   ./run.sh      to start both servers"
echo ""
