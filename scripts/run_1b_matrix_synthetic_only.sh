#!/usr/bin/env bash
# Parallel-safe subset of the 1B matrix: synthetic-method buckets only.
# Designed to run alongside the main run_1b_matrix.sh runner without
# colliding (each bucket has a unique output path; gates prevent re-work).
#
# Order is REVERSE of the main runner's natural progression so the two
# processes' bucket queues don't immediately collide:
#   synthetic / pii_fixed   / v2_noisy   (canonical + phones)
#   synthetic / pii_fixed   / v1_rich    (canonical + phones)
#   synthetic / pii_varying / v2_noisy   (canonical + phones)
#   synthetic / pii_varying / v1_rich    (canonical + phones)
#   synthetic / pii_varying / v0_minimal (canonical + phones)
#
# Total: 10 invocations (5 canonical + 5 phones-only).
#
# Usage:
#   scripts/run_1b_matrix_synthetic_only.sh

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs

if [[ -f "$ROOT/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/.venv/bin/activate"
fi
export PYTHONUNBUFFERED=1

ALIAS="llama-3-2-1b"

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  echo
  echo "============================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "============================================================"
  echo "cmd: $*"
  local _t0
  _t0=$(date +%s)
  # `|| true` absorbs SIGBUS/SIGSEGV during torch process teardown that
  # has been observed on macOS after outputs are already on disk.
  "$@" 2>&1 | tee -a "$logfile" || true
  local _rc=${PIPESTATUS[0]}
  echo "elapsed: $(( $(date +%s) - _t0 ))s  (rc=$_rc)"
  return 0
}

gate() {
  local marker="$1"
  if [[ -e "$marker" ]]; then
    echo "[skip — already exists] $marker"
    return 1
  fi
  return 0
}

run_bucket() {
  local disent="$1" variant="$2"
  local tag="__${disent}__synthetic__${variant}"
  local canon_md="results/layer_sweep__${ALIAS}${tag}.md"
  if gate "$canon_md"; then
    run "SWEEP [$ALIAS] $disent / synthetic / $variant (canonical)" \
      "logs/sweep_${ALIAS}${tag}_canonical.log" \
      layer-sweep --model "$ALIAS" \
        --variant "$variant" --method synthetic --disentanglement "$disent"
  fi
  local phones_md="results/layer_sweep__${ALIAS}__phones${tag}.md"
  if gate "$phones_md"; then
    run "SWEEP [$ALIAS] $disent / synthetic / $variant (phones)" \
      "logs/sweep_${ALIAS}${tag}_phones.log" \
      layer-sweep --model "$ALIAS" --pii-types phones \
        --variant "$variant" --method synthetic --disentanglement "$disent"
  fi
}

START_TS=$(date +%s)
echo "Synthetic-only matrix runner — alias: $ALIAS"

# Reverse order — pii_fixed first, then pii_varying, to lag away from the
# main runner's pii_varying-first natural order
for variant in v2_noisy v1_rich; do
  run_bucket pii_fixed "$variant"
done
for variant in v2_noisy v1_rich v0_minimal; do
  run_bucket pii_varying "$variant"
done

END_TS=$(date +%s)
echo
echo "============================================================"
echo "Synthetic-only runner done. Total wall-time: $(( (END_TS - START_TS) / 60 )) min"
echo "============================================================"
