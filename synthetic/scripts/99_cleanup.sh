#!/usr/bin/env bash
# Tidy the repo for submission. NON-destructive: nothing is deleted, files are moved to
# archive/ (add archive/ to the repo or delete it yourself after looking).
# Usage: ./scripts/99_cleanup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p archive
# one-off launchers and scratch files from the training sessions
for f in run_rest.sh run_abl.sh nohup.out; do
  [ -e "$f" ] && mv -n "$f" archive/ && echo "moved $f"
done
# logs and local Windows/editor leftovers
for f in logs __pycache__ .pytest_cache .vscode; do
  [ -e "$f" ] && [ "$f" = "logs" ] && mv -n logs archive/logs && echo "moved logs/"
done
# fix .gitignore: drop the PowerShell wrapper lines, ignore raw runs and caches
if [ -f .gitignore ]; then
  grep -v -e "^@'$" -e "^'@ | Set-Content" .gitignore > .gitignore.tmp || true
  mv .gitignore.tmp .gitignore
fi
for pat in "runs/" "logs/" "archive/" "__pycache__/" "*.pyc" ".pytest_cache/" ".vscode/"; do
  grep -qxF "$pat" .gitignore 2>/dev/null || echo "$pat" >> .gitignore
done
echo ".gitignore now:"; cat .gitignore
echo "Review with: git status"
