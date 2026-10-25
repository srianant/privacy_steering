#!/usr/bin/env bash
# Step 2e focused re-sweep (audit/bos_pooling/PROTOCOL_step2e_resweep.md §2), resumable.
#
# Runs every (model, PII, bucket) of the protocol with the amended gate at fixed alpha 2,
# 40 prompts x 3 resamples, every second layer then +-1 refinement. A run whose output
# JSON already exists is skipped, so the script can be stopped and restarted at any time;
# a stopped run resumes at layer granularity from its .partial.json checkpoint (2026-10-24).
#
#   nohup scripts/resweep_step2e.sh > logs/resweep_step2e_$(date +%Y%m%d_%H%M).log 2>&1 &
#   scripts/resweep_step2e.sh --models llama-3-1-8b          # one model only
#   scripts/resweep_step2e.sh --dry-run                        # list what would run
#
# Each model is swept only if scripts/verify_vectors.py --strict passes for it.
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src PYTHONUNBUFFERED=1
PY=.venv/bin/python
N=40; STRIDE=2; TAG="__n${N}__s${STRIDE}"
MODELS="llama-3-1-8b qwen-3-8b llama-3-2-1b"
DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --models) MODELS="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown arg $1"; exit 2 ;;
  esac
done

sweep() { # alias pii disent method variant
  local out="results/outputs/$1/layer_sweep/$2__$3__$4__$5${TAG}.json"
  if [ -e "$out" ]; then echo "[skip, done] $1 $2 $3/$4/$5"; return; fi
  echo "=== SWEEP $1 $2 $3/$4/$5 $(date) ==="
  [ $DRY -eq 1 ] && return
  $PY -m pipelines.layer_sweep --model "$1" --pii-types "$2" --disentanglement "$3" --method "$4" \
      --variant "$5" --n-per-seed $N --layer-stride $STRIDE || echo "FAILED $1 $2 $3/$4/$5"
}

for alias in $MODELS; do
  echo "=== VERIFY $alias $(date) ==="
  if [ $DRY -eq 0 ] && ! $PY scripts/verify_vectors.py --alias "$alias" --strict > /dev/null 2>&1; then
    echo "VERIFY FAILED for $alias (run scripts/verify_vectors.py --alias $alias --strict); skipping"; continue
  fi
  sweep "$alias" addresses pii_varying pronoun v0_minimal
  sweep "$alias" addresses pii_varying synthetic v1_rich
  sweep "$alias" names pii_varying multi_pronoun v1_multipronoun
  sweep "$alias" names pii_varying synthetic v2_noisy
  if [ "$alias" = "llama-3-1-8b" ]; then sweep "$alias" phones pii_varying synthetic v2_noisy
  else sweep "$alias" phones pii_varying pronoun v0_minimal; fi
  sweep "$alias" phones pii_fixed synthetic v2_noisy
done
echo "=== ALL DONE $(date) ==="
echo "Now: PYTHONPATH=src $PY audit/bos_pooling/eval_step2e.py"
