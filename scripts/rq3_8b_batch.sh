#!/usr/bin/env bash
# RQ3 step-4 mid-tone full chain for llama-3-1-8b.
# Sequential: (1) extract v_tone (comprehension-mode, mean-pool) for 8B,
# (2) tone layer sweep with that dim, (3) step-4 mid-tone at the peak layer.
#
# Run from project root. Logs to results/llama-3-1-8b/eval/8b_batch.log.

set -e
cd "$(dirname "$0")/.."

LOG=results/llama-3-1-8b/eval/8b_batch.log
mkdir -p "$(dirname $LOG)"
exec > >(tee -a "$LOG") 2>&1

echo "==== $(date -Iseconds) RQ3 8B batch: start ===="

if [ -d vectors/tone/comprehension_mode__mean__llama-3-1-8b ]; then
  echo
  echo "==== STEP 1/3: SKIP (v_tone for 8B already on disk) ===="
else
  echo
  echo "==== STEP 1/3: extract v_tone (comprehension_mode mean-pool) for 8B ===="
  .venv/bin/python -u src/pipelines/extract_vectors.py \
      --model llama-3-1-8b --only tone --token-pos mean
fi

echo
echo "==== STEP 2/3: tone layer sweep on 8B (comprehension_mode__mean, low, alpha=2) ===="
.venv/bin/python -u scripts/rq3_tone_layer_sweep.py \
    --model llama-3-1-8b --dim comprehension_mode__mean \
    --direction low --alpha 2

PEAK_JSON=results/outputs/llama-3-1-8b/eval/tone_layer_sweep__comprehension_mode__mean__low.json
PEAK=$(.venv/bin/python -c "import json; print(json.load(open('$PEAK_JSON'))['peak_layer'])")
TONE_LAYER=$((PEAK + 1))  # 1-indexed for step-4
echo
echo "==== peak layer (0-indexed) = $PEAK ; using TONE_LAYER (1-indexed) = $TONE_LAYER ===="

echo
echo "==== STEP 3/3: rq3 step-4 mid-tone on 8B at L$TONE_LAYER ===="
.venv/bin/python -u scripts/rq3_step4_midtone.py \
    --alias llama-3-1-8b \
    --tone-layer "$TONE_LAYER" \
    --tone-dim comprehension_mode__mean

echo
echo "==== $(date -Iseconds) RQ3 8B batch: done ===="
