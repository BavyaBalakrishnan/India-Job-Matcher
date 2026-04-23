#!/usr/bin/env bash
# ------------------------------------------------------------
# Initializes git (if needed) and pushes the repo to GitHub
# Usage:
#   ./push.sh <github-repo-url> "commit message"
#
# Examples:
#   ./push.sh https://github.com/yourname/job-recommender.git "Initial commit"
#   ./push.sh                                 # uses existing remote + default msg
# ------------------------------------------------------------
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

REPO_URL="${1:-}"
COMMIT_MSG="${2:-Update: $(date '+%Y-%m-%d %H:%M:%S')}"

# ---------- git init ----------
if [ ! -d ".git" ]; then
  echo "📦  Initializing new git repo..."
  git init
  git branch -M main
fi

# ---------- safety: ensure .env not tracked ----------
if git ls-files --error-unmatch backend/.env >/dev/null 2>&1; then
  echo "⚠️   backend/.env is tracked! Removing from git (kept locally)..."
  git rm --cached backend/.env
fi

# ---------- remote ----------
if [ -n "$REPO_URL" ]; then
  if git remote | grep -q "^origin$"; then
    echo "🔗  Updating existing 'origin' remote → $REPO_URL"
    git remote set-url origin "$REPO_URL"
  else
    echo "🔗  Adding 'origin' remote → $REPO_URL"
    git remote add origin "$REPO_URL"
  fi
fi

if ! git remote | grep -q "^origin$"; then
  echo "❌  No 'origin' remote set."
  echo "    Run: ./push.sh https://github.com/<user>/<repo>.git"
  exit 1
fi

# ---------- commit + push ----------
echo "➕  Staging files..."
git add .

if git diff --cached --quiet; then
  echo "ℹ️   Nothing to commit."
else
  echo "💬  Committing: $COMMIT_MSG"
  git commit -m "$COMMIT_MSG"
fi

echo "🚀  Pushing to origin/main..."
git push -u origin main

echo ""
echo "✅  Push complete!"
