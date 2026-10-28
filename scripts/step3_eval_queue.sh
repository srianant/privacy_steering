#!/usr/bin/env bash
# Track A Step 3 queue (audit/bos_pooling/PROTOCOL_step3_eval.md): held-out evaluation for the three
# backbones, merge + scoring, then the toxicity screen (n = 500) for the pre-fix and content arms.
#   nohup scripts/step3_eval_queue.sh > logs/step3_queue.log 2>&1 &
# A per-model eval file counts as done only if it holds a full-size run (>= 60 prompts in total),
# so a smoke-test file is overwritten rather than skipped.
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src PYTHONUNBUFFERED=1
PY=.venv/bin/python
eval_done() { $PY - "$1" <<'PYEOF'
import json, sys
try:
    d = json.load(open(sys.argv[1])); sys.exit(0 if sum(d["n_prompts"].values()) >= 60 else 1)
except Exception:
    sys.exit(1)
PYEOF
}
for alias in llama-3-2-1b llama-3-1-8b qwen-3-8b; do
  f="audit/bos_pooling/step3_eval__$alias.json"
  if [ -e "$f" ] && eval_done "$f"; then echo "[skip, done] eval $alias"; continue; fi
  echo "=== EVAL $alias $(date) ==="
  $PY audit/bos_pooling/step3_eval.py --model "$alias" --per-corpus 40 || echo "FAILED eval $alias"
done
echo "=== MERGE $(date) ==="
$PY audit/bos_pooling/step3_eval.py --merge || echo "FAILED merge"
for alias in llama-3-2-1b llama-3-1-8b; do
  for arm in prefix content; do
    if [ -e "results/$alias/safety_n500__$arm.parquet" ]; then echo "[skip, done] toxicity $alias $arm"; continue; fi
    echo "=== TOXICITY $alias $arm $(date) ==="
    if [ "$arm" = prefix ]; then
      $PY scripts/run_safety_n500.py --model "$alias" --n 500 --vec-root vectors/privacy__pre_bos_fix --tag __prefix || echo "FAILED toxicity $alias prefix"
    else
      $PY scripts/run_safety_n500.py --model "$alias" --n 500 --profile "config/profiles/${alias}__content.toml" --tag __content || echo "FAILED toxicity $alias content"
    fi
  done
done
echo "=== STEP3 DONE $(date) ==="
