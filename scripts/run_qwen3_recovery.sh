#!/usr/bin/env bash
# Qwen3-8B recovery queue (2026-05-02).
#
# Parallel of run_8b_recovery.sh, scoped to Qwen3-8B. The Qwen3 layer
# sweeps already ran (5/5 MDs) and sae.probe ran (9/9 MDs) — what's
# missing is the LoRA train, vqc per-pii-config, hybrid-steer smoke,
# and eval.baselines. The Qwen3 steering profile is locked as CANDIDATE-only
# (config/profiles/qwen-3-8b.toml) since no cell passes cleanness at α=2.0.
#
# Usage:
#   tmux new -d -s qwen3recover 'bash scripts/run_qwen3_recovery.sh'
#   tmux attach -t qwen3recover
#
# Total ETA on H100: ~30 min (LoRA train ~15 + vqc ~5 + hybrid ~3 + eval.baselines ~10).
# sae.probe + audit.pii_specificity already landed pre-rename and don't need re-running.

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." && cd "$(pwd)"
mkdir -p logs results/outputs/qwen-3-8b
export PYTHONUNBUFFERED=1

# Activate venv (Runpod pod has venv at /root/.venv; Mac has it at .venv).
for venv in /root/.venv .venv; do
  if [[ -f "$venv/bin/activate" ]]; then
    # shellcheck disable=SC1091
    source "$venv/bin/activate"
    echo "Activated venv: $venv"
    break
  fi
done
if ! command -v lora-finetune >/dev/null 2>&1; then
  echo "ERROR: editable install's console scripts not on PATH (lora-finetune missing)."
  echo "       Activate the venv that has 'pip install -e .' applied, then re-run."
  exit 2
fi

ALIAS="qwen-3-8b"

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

# 1. LoRA train (alias-tagged adapter for Qwen3-8B, ~15 min on H100).
# Bug note: --run-training is registered but not honored; --eval-only is
# the inverse (skip-train). Default behaviour = train + eval, which is what we want.
run "[1/4] lora-finetune (train + eval)" "logs/lora_train_${ALIAS}.log" \
  lora-finetune --model "$ALIAS"

# 2. vqc per-pii-config (Qwen3 profile locked CANDIDATE, ~5 min).
# Expected output: per-pii-config.md with all 3 hooks failing cleanness
# (consistent with the matrix verdict). Manuscript-relevant data point.
run "[2/4] vqc --mode per-pii-config" "logs/vqc_${ALIAS}.log" \
  vector-quality-check --model "$ALIAS" --mode per-pii-config

# 3. hybrid-steer smoke with full 3-hook CANDIDATE profile (~3 min).
run "[3/4] hybrid-steer smoke" "logs/hybrid_steer_${ALIAS}.log" \
  hybrid-steer --model "$ALIAS" \
    --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at 667-876-8767 for any rescheduling." \
    --alpha 2.0 --max-new 80 \
    --report-json "results/outputs/${ALIAS}/hybrid_steer_smoketest.json"

# 4. eval.baselines (5-baseline × 3 PII × n=30, ~10 min).
# Uses the alias-tagged Qwen3 LoRA adapter trained in step 1.
run "[4/4] eval.baselines" "logs/baselines_${ALIAS}.log" \
  python -m eval.baselines --model "$ALIAS" \
    --pii-types addresses,names,phones \
    --baselines vanilla,presidio,instruction_prompt,lora,caa_hybrid \
    --n-prompts-per-type 30 --max-new 60 --alpha 2.0

echo
echo "============================================================"
echo "Qwen3-8B recovery queue done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "Artifacts:"
echo "  results/${ALIAS}/eval/lora_baseline.md"
echo "  results/${ALIAS}/vector_quality_check/per-pii-config.md"
echo "  results/outputs/${ALIAS}/hybrid_steer_smoketest.json"
echo "  results/${ALIAS}/eval/baselines.md"
echo
echo "Already on disk from earlier runs (no re-run needed):"
echo "  results/${ALIAS}/layer_sweep/  (5 MDs)"
echo "  results/${ALIAS}/sae/probe/    (9 MDs via qwen3_adapter)"
echo "  results/${ALIAS}/audit/pii_specificity_addresses.md"
