#!/usr/bin/env bash
# Re-extract activations with --token-pos mean for 8B + Qwen3 (2026-05-02).
#
# vqc per-pii-config requires `mean`-reduction activation caches to compute
# the M2-uniform-config vs per-PII-config geometric head-to-head (A&U / MMD
# / SSL / SP cells). The original 8B + Qwen3 runs (2026-05-02 Runpod) used
# the default `last` reduction, leaving vqc unable to populate the M2
# comparison cells.
#
# This runner re-extracts each variant × model with `--token-pos mean`,
# producing distinct `__mean.pt` cache files (the existing `__last.pt`
# files are untouched). Then re-runs vqc per-pii-config on both models.
#
# Usage:
#   tmux new -d -s mean_extract 'bash scripts/run_mean_activation_extraction.sh'
#   tmux attach -t mean_extract
#
# Total ETA on H100: ~50 min (8 extract-vectors invocations × ~5 min + 2 vqc × ~5 min).

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." && cd "$(pwd)"
mkdir -p logs
export PYTHONUNBUFFERED=1

for venv in /root/.venv .venv; do
  if [[ -f "$venv/bin/activate" ]]; then
    # shellcheck disable=SC1091
    source "$venv/bin/activate"
    echo "Activated venv: $venv"
    break
  fi
done
if ! command -v extract-vectors >/dev/null 2>&1; then
  echo "ERROR: extract-vectors not on PATH; activate the editable-install venv first."
  exit 2
fi

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  echo
  echo "============================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "============================================================"
  echo "cmd: $*"
  local _t0; _t0=$(date +%s)
  "$@" 2>&1 | tee "$logfile" || true
  echo "elapsed: $(( $(date +%s) - _t0 ))s"
}

VARIANTS=(v0_minimal v1_rich v2_noisy v1_multipronoun)
ALIASES=(llama-3-1-8b qwen-3-8b)

for ALIAS in "${ALIASES[@]}"; do
  for VARIANT in "${VARIANTS[@]}"; do
    run "extract-vectors --model $ALIAS --variant $VARIANT --token-pos mean" \
      "logs/extract_${ALIAS}_${VARIANT}_mean.log" \
      extract-vectors --model "$ALIAS" --variant "$VARIANT" --token-pos mean
  done
done

for ALIAS in "${ALIASES[@]}"; do
  run "vector-quality-check --model $ALIAS --mode per-pii-config (mean activations)" \
    "logs/vqc_${ALIAS}_mean.log" \
    vector-quality-check --model "$ALIAS" --mode per-pii-config
done

echo
echo "============================================================"
echo "Mean activation re-extraction + vqc done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "New artifacts:"
echo "  results/llama-3-1-8b/vector_quality_check/per-pii-config.md"
echo "  results/qwen-3-8b/vector_quality_check/per-pii-config.md"
echo "Mean caches:"
echo "  vectors/_activation_cache/*__mean.pt (new, alongside existing __last.pt)"
