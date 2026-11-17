#!/usr/bin/env bash
set -euo pipefail

# Hourly automated Git sync script
# Checks for uncommitted changes, verifies test suite, and pushes to origin/main.

cd "$(dirname "$0")/.."

echo "[$(date -u +"%Y-%m-%dT%H:%M:%SZ")] Checking repository status..."

if [[ -z $(git status --porcelain) ]]; then
    echo "Working tree clean, nothing to commit."
    exit 0
fi

echo "Changes detected:"
git status --short

echo "Running test suite before committing..."
uv run pytest tests/

echo "Staging changes..."
git add .

COMMIT_MSG="chore(sync): automated repository sync $(date -u +"%Y-%m-%d %H:%M UTC")"
echo "Committing with message: ${COMMIT_MSG}"
git commit -m "${COMMIT_MSG}"

echo "Pushing to GitHub origin/main..."
git push origin main

echo "[$(date -u +"%Y-%m-%dT%H:%M:%SZ")] Automated Git sync completed successfully."
