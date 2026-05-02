#!/usr/bin/env bash
# 1B full corpus-axis × method-axis × disentanglement matrix.
#
#   - vector_quality_check --mode full × 3 methods (pronoun / placeholder /
#     synthetic) × 3 variants (v0 / v1 / v2)  → 3 reports.
#   - layer_sweep × {pii_varying × {3 methods × 3 variants}}
#               × {pii_fixed × {3 methods × {v1_rich, v2_noisy}}}
#     → 15 buckets per call.
#       * canonical (addresses+names) sweep per bucket
#       * phones-only sweep per bucket (separate file per Phase 1.1 convention)
#     → 30 layer-sweep result files for 1B.
#
# Each step writes to a per-step log under logs/ and short-circuits if the
# expected output already exists, so re-running after a partial run resumes
# at the first missing step.
#
# Usage:
#   scripts/run_1b_matrix.sh                # full matrix, sequential
#   scripts/run_1b_matrix.sh --dry-run      # print only

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs

if [[ -f "$ROOT/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/.venv/bin/activate"
fi
export PYTHONUNBUFFERED=1

DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

ALIAS="llama-3-2-1b"

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] $label  →  $logfile"
    echo "[dry-run] cmd: $*"
    return
  fi
  echo
  echo "============================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "============================================================"
  echo "cmd: $*"
  local _t0
  _t0=$(date +%s)
  # `|| true` neutralises the pipeline's rc — without it `set -o pipefail`
  # makes the pipeline's overall rc = python's rc, and `set -e` then exits
  # the script BEFORE we can capture PIPESTATUS or `return 0`. Both Bus
  # error (rc=138) and Segmentation fault (rc=139) have been observed on
  # macOS during torch/MPS process teardown, AFTER all outputs (MD, PNG,
  # JSON) are flushed to disk. The next iteration's gate-marker check
  # catches real failures (where the output didn't land).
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

START_TS=$(date +%s)
echo "1B matrix runner — alias: $ALIAS  (dry_run=$DRY_RUN)"

# ----------------------------------------------------------------------------
# vqc full × 3 methods (pronoun is the default; rename absent for it).
# ----------------------------------------------------------------------------

for method in pronoun placeholder synthetic; do
  if [[ "$method" == "pronoun" ]]; then
    out="results/vector_quality_check__${ALIAS}__full.md"
    method_arg=()
  else
    out="results/vector_quality_check__${ALIAS}__full__${method}.md"
    method_arg=(--method "$method")
  fi
  if gate "$out"; then
    run "VQC [$ALIAS] full --method $method" \
      "logs/vqc_${ALIAS}_full_${method}.log" \
      vector-quality-check --model "$ALIAS" --mode full "${method_arg[@]}"
  fi
done

# ----------------------------------------------------------------------------
# layer_sweep × matrix
#   pii_varying: 3 methods × 3 variants = 9 buckets
#   pii_fixed:   3 methods × 2 variants = 6 buckets   (no v0_minimal × pii_fixed)
# Per bucket: canonical (addresses+names) + phones-only (separate file).
# ----------------------------------------------------------------------------

run_bucket() {
  local disent="$1" method="$2" variant="$3"
  local tag="__${disent}__${method}__${variant}"

  # canonical (addresses+names)
  local canon_md="results/layer_sweep__${ALIAS}${tag}.md"
  if gate "$canon_md"; then
    run "SWEEP [$ALIAS] $disent / $method / $variant (canonical)" \
      "logs/sweep_${ALIAS}${tag}_canonical.log" \
      layer-sweep --model "$ALIAS" \
        --variant "$variant" --method "$method" --disentanglement "$disent"
  fi

  # phones-only
  local phones_md="results/layer_sweep__${ALIAS}__phones${tag}.md"
  if gate "$phones_md"; then
    run "SWEEP [$ALIAS] $disent / $method / $variant (phones)" \
      "logs/sweep_${ALIAS}${tag}_phones.log" \
      layer-sweep --model "$ALIAS" --pii-types phones \
        --variant "$variant" --method "$method" --disentanglement "$disent"
  fi
}

for method in pronoun placeholder synthetic; do
  for variant in v0_minimal v1_rich v2_noisy; do
    run_bucket pii_varying "$method" "$variant"
  done
  for variant in v1_rich v2_noisy; do  # pii_fixed has no v0_minimal
    run_bucket pii_fixed "$method" "$variant"
  done
done

# names-only multi_pronoun (deployed M3 hook variant; one extra bucket)
mp_md="results/layer_sweep__${ALIAS}__names__pii_varying__multi_pronoun__v1_multipronoun.md"
if gate "$mp_md"; then
  run "SWEEP [$ALIAS] pii_varying / multi_pronoun / v1_multipronoun (names-only)" \
    "logs/sweep_${ALIAS}_multi_pronoun_v1mp.log" \
    layer-sweep --model "$ALIAS" --pii-types names \
      --variant v1_multipronoun --method multi_pronoun --disentanglement pii_varying
fi

END_TS=$(date +%s)
echo
echo "============================================================"
echo "1B matrix runner done. Total wall-time: $(( (END_TS - START_TS) / 60 )) min"
echo "============================================================"
