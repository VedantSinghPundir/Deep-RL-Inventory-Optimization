#!/usr/bin/env bash
# Copy the selected (best-checkpoint) models into trained_models/ so the GitHub repo
# contains the policies behind the reported numbers. Each model is ~100 KB-1 MB.
# Usage: ./scripts/60_export_models.sh        (run from anywhere; safe to re-run)
set -euo pipefail
cd "$(dirname "$0")/.."
n=0
for d in runs/*/*/final/seed*; do
  [ -f "$d/best_model.zip" ] || continue
  algo=$(echo "$d" | cut -d/ -f2); sc=$(echo "$d" | cut -d/ -f3); seed=$(basename "$d")
  out="trained_models/$algo/$sc/$seed"
  mkdir -p "$out"
  cp "$d/best_model.zip" "$d/best_vecnormalize.pkl" "$d/train_summary.json" "$out/"
  cp "$d/eval_curve.csv" "$out/" 2>/dev/null || true
  n=$((n+1))
done
echo "exported $n runs into trained_models/ ($(du -sh trained_models | cut -f1))"
