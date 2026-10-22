#!/usr/bin/env bash
# RQ3 8B parity batch — replicates the full 1B pipeline on 8B for fair
# cross-model comparison.
#
# 1B procedure (already done): formality_gyafc_clean__low layer sweep → L09 peak
#                              mid-tone diagnostic at L09 across 6 (corpus × pooling) configs
#                              winner = comprehension_mode__mean
#                              step 4 mid-tone at L09 with comprehension_mode__mean → 11/18
#                              capability cost on the 4 cleanest cells
#
# 8B parity:
#   STEP 1: extract — already done (mean-pool tone vectors for all 6 configs on 8B)
#   STEP 2: tone layer sweep — formality_gyafc_clean__low sweep already on disk → L04 peak
#           (lockable as TONE_LAYER=5 in 1-indexed convention)
#   STEP 3: 6-config mid-tone diagnostic at TONE_LAYER=5 (judge_baseline=fresh for 8B parity)
#   STEP 4: re-run step-4 mid-tone at TONE_LAYER=5 with the winning v_tone config
#   STEP 5: capability cost at TONE_LAYER=5 on the same 4 1B-canonical configs
#
# Run from project root. Logs to results/llama-3-1-8b/eval/8b_parity_batch.log.

set -e
cd "$(dirname "$0")/.."

LOG=results/llama-3-1-8b/eval/8b_parity_batch.log
mkdir -p "$(dirname $LOG)"
exec > >(tee -a "$LOG") 2>&1

echo "==== $(date -Iseconds) RQ3 8B parity batch: start ===="

# Locked tone layer for 8B = peak of formality_gyafc_clean__low sweep on 8B (L04
# 0-indexed → L05 1-indexed). Mirrors the 1B procedure where the locked layer
# came from gyafc_clean__low's sweep (L09 1-indexed).
TONE_LAYER=5

echo
echo "==== STEP 1/5 + STEP 2/5: SKIP — extraction + sweep on disk ===="
echo "Locked tone layer: TONE_LAYER=$TONE_LAYER (1-indexed) for 8B."

DIMS=(formality formality__mean formality_gyafc formality_gyafc_clean formality_gyafc_clean__mean comprehension_mode__mean)

echo
echo "==== STEP 3/5: 6-config mid-tone diagnostic at L$TONE_LAYER on 8B ===="
for D in "${DIMS[@]}"; do
  echo
  echo "--- diagnostic: dim=$D ---"
  .venv/bin/python -u scripts/rq3_midtone_diagnostic.py \
      --alias llama-3-1-8b --tone-layer "$TONE_LAYER" --dim "$D" \
      --judge-baseline fresh
done

echo
echo "==== STEP 3 done. Picking winner from clean-cell counts. ===="
WINNER=$(.venv/bin/python -c "
import json, glob
from pathlib import Path
ROOT = Path('/Users/admin/Code/privacy_steering')
best = (-1, None)
for fp in sorted(glob.glob(str(ROOT / 'results/outputs/llama-3-1-8b/eval/rq3_midtone_diagnostic__*__L$(printf %02d $TONE_LAYER).json'))):
    j = json.loads(open(fp).read())
    n_clean = j.get('overall_clean', 0)
    if n_clean > best[0]:
        best = (n_clean, j['dim'])
print(best[1] or 'comprehension_mode__mean')
")
echo "Winning config (most clean cells in diagnostic): $WINNER"

echo
echo "==== STEP 4/5: step-4 mid-tone on 8B at L$TONE_LAYER with $WINNER ===="
.venv/bin/python -u scripts/rq3_step4_midtone.py \
    --alias llama-3-1-8b \
    --tone-layer "$TONE_LAYER" \
    --tone-dim "$WINNER"

echo
echo "==== STEP 5/5: capability cost on 8B at L$TONE_LAYER ===="
.venv/bin/python -u scripts/rq3_capability_cost.py \
    --alias llama-3-1-8b \
    --tone-layer "$TONE_LAYER" \
    --n 100

echo
echo "==== $(date -Iseconds) RQ3 8B parity batch: done ===="
