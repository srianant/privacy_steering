#!/usr/bin/env bash
# Step 2e follow-up (committed_criteria.md addendum 2026-10-23, "fixed alpha"): cells that passed
# coherence at no layer at alpha 2 are repeated once at alpha 1.0. Applies to the deployed names
# bucket on every model whose alpha-2 outcome failed coherence_pass. Resumable (checkpoints) and
# skips runs whose output exists. Usage:
#   nohup scripts/resweep_alpha1_names.sh [--after <logfile-with-ALL-DONE>] > logs/alpha1_names_$(date +%Y%m%d_%H%M).log 2>&1 &
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src PYTHONUNBUFFERED=1
PY=.venv/bin/python
AFTER=""
[ "${1:-}" = "--after" ] && AFTER="$2"
if [ -n "$AFTER" ]; then until grep -q '=== ALL DONE' "$AFTER" 2>/dev/null; do sleep 60; done; fi
needs_alpha1() { # alias -> 0 if the alpha-2 names outcome failed coherence
  local j="results/outputs/$1/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun__n40__s2.json"
  [ -e "$j" ] || { echo "no alpha-2 result for $1 names; skipping"; return 1; }
  $PY - "$j" <<'PYEOF'
import json, sys
o = json.load(open(sys.argv[1]))["outcomes"]["names"]
sys.exit(0 if not o["cleanness"].get("coherence_pass", True) else 1)
PYEOF
}
for alias in llama-3-2-1b llama-3-1-8b qwen-3-8b; do
  out="results/outputs/$alias/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun__alpha1__n40__s2.json"
  if [ -e "$out" ]; then echo "[skip, done] $alias names alpha1"; continue; fi
  if needs_alpha1 "$alias"; then
    echo "=== SWEEP alpha1 $alias names pii_varying/multi_pronoun/v1_multipronoun $(date) ==="
    $PY -m pipelines.layer_sweep --model "$alias" --pii-types names --disentanglement pii_varying --method multi_pronoun \
        --variant v1_multipronoun --alpha 1.0 --n-per-seed 40 --layer-stride 2 || echo "FAILED alpha1 $alias names"
  else
    echo "[not needed] $alias names passed coherence at alpha 2"
  fi
done
echo "=== ALPHA1 DONE $(date) ==="
