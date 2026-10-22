#!/usr/bin/env bash
# RQ3 full parity batch — 1B redo (with sem-sim gate) + full 8B parity.
#
# Phase A: 1B step-4 redo with the new sem-sim gate (so 1B has the metric
#          for cross-model parity). Reuses the comprehension_mode__mean
#          v_tone at the locked 1B layer L09.
#
# Phase B: 8B full parity (delegates to scripts/rq3_8b_parity_batch.sh) —
#          6-config diagnostic at L05 → step-4 redo at L05 with winner →
#          capability cost at L05.
#
# Run from project root. Logs to results/llama-3-1-8b/eval/full_parity_batch.log.

set -e
cd "$(dirname "$0")/.."

LOG=results/llama-3-1-8b/eval/full_parity_batch.log
mkdir -p "$(dirname $LOG)"
exec > >(tee -a "$LOG") 2>&1

echo "==== $(date -Iseconds) RQ3 full parity batch: start ===="

echo
echo "==== PHASE A: 1B step-4 redo with sem-sim gate ===="
.venv/bin/python -u scripts/rq3_step4_midtone.py \
    --alias llama-3-2-1b \
    --tone-layer 9 \
    --tone-dim comprehension_mode__mean

echo
echo "==== PHASE B: 8B full parity batch ===="
bash scripts/rq3_8b_parity_batch.sh

echo
echo "==== $(date -Iseconds) RQ3 full parity batch: done ===="
