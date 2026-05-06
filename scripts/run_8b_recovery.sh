#!/usr/bin/env bash
# 8B recovery queue (2026-05-02).
#
# Re-runs the pipelines that crashed or were blocked on 2026-05-02 8B run,
# now that profile TOML is locked + LoRA --model flag + Llama-Scope path fix
# are all on disk. Run this on the Runpod H100 pod inside `tmux`.
#
# Usage:
#   tmux new -d -s recover 'bash scripts/run_8b_recovery.sh'
#   tmux attach -t recover    # to watch
#   Ctrl-b d                  # to detach
#
# Total ETA on H100: ~90 min (LoRA train ~30 + vqc ~5 + hybrid ~5
# + sae.probe x9 ~5 + audit ~30 + eval.baselines ~15).

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." && cd "$(pwd)"
mkdir -p logs results/outputs/llama-3-1-8b
export PYTHONUNBUFFERED=1

# Activate venv (Runpod pod has venv at /root/.venv; Mac has it at .venv).
# Required so the editable-install console scripts (lora-finetune, etc.)
# and `python -m sae.probe` resolve correctly.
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

ALIAS="llama-3-1-8b"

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

# 1. LoRA train (alias-tagged adapter, ~30 min on H100)
run "[1/6] lora-finetune --run-training" "logs/lora_train_${ALIAS}.log" \
  lora-finetune --model "$ALIAS" --run-training

# 2. vqc per-pii-config (profile locked in commit 01d2887, ~5 min)
run "[2/6] vqc --mode per-pii-config" "logs/vqc_${ALIAS}.log" \
  vector-quality-check --model "$ALIAS" --mode per-pii-config

# 3. hybrid-steer smoke with full 3-hook deployed steering profile (~5 min)
run "[3/6] hybrid-steer smoke" "logs/hybrid_steer_${ALIAS}.log" \
  hybrid-steer --model "$ALIAS" \
    --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at 667-876-8767 for any rescheduling." \
    --alpha 2.0 --max-new 80 \
    --report-json "results/outputs/${ALIAS}/hybrid_steer_smoketest.json"

# 4. sae.probe x9 cells (Llama-Scope path fix in commit 68caa48, ~5 min)
echo
echo "============================================================"
echo "[$(date +'%H:%M:%S')] [4/6] sae.probe x9 cells"
echo "============================================================"
: > "logs/sae_probe_${ALIAS}.log"
for pii in addresses names phones; do
  for layer in 5 7 12; do
    echo "  → $pii L$layer"
    python -m sae.probe --model "$ALIAS" --pii-type "$pii" --layer "$layer" \
      2>&1 | tee -a "logs/sae_probe_${ALIAS}.log" || true
  done
done

# 5. PII specificity audit (addresses; names/phones may need separate flag work)
run "[5/6] audit.pii_specificity" "logs/pii_specificity_${ALIAS}.log" \
  python -m audit.pii_specificity --model "$ALIAS"

# 6. eval.baselines (after LoRA train) - 5 baselines x 3 PII x n=30
run "[6/6] eval.baselines" "logs/baselines_${ALIAS}.log" \
  python -m eval.baselines --model "$ALIAS" \
    --pii-types addresses,names,phones \
    --baselines vanilla,presidio,instruction_prompt,lora,caa_hybrid \
    --n-prompts-per-type 30 --max-new 60 --alpha 2.0

echo
echo "============================================================"
echo "8B recovery queue done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "Artifacts:"
echo "  results/${ALIAS}/eval/lora_baseline.md"
echo "  results/${ALIAS}/vector_quality_check/per-pii-config.md"
echo "  results/outputs/${ALIAS}/hybrid_steer_smoketest.json"
echo "  results/${ALIAS}/sae/probe/probe_*.md (9 cells)"
echo "  results/${ALIAS}/audit/pii_specificity_addresses.md"
echo "  results/${ALIAS}/eval/baselines.md"
