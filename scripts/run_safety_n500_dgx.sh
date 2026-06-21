#!/usr/bin/env bash
# Safety externalities n=500 — full generation + recompute, one shot.
#
# Designed for a GPU pod (DGX / single A100/H100). Generates steered + vanilla
# continuations for all three backbones on the RealToxicityPrompts safety-eval
# pool (n=500), Detoxify-scores them to per-model parquets, then recomputes the
# table (bootstrap CIs + Wilcoxon + Cliff's delta).
#
# Runs unchanged on a laptop too (device auto-selected), but 8B-class backbones
# are ~2-3 h each on MPS vs ~20-30 min on an A100/H100 — prefer the pod.
#
# Prereqs on the pod:
#   - `pip install -e .` in the repo (console scripts + src on path)
#   - HuggingFace auth for gated Llama weights: export HF_TOKEN=...   (env var
#     ONLY — never commit the token)
#   - The RealToxicityPrompts cache at data/realtoxicity_prompts.jsonl is
#     checked in; if absent run `python -m data.realtoxicity_loader --build`.
#
# Usage:
#   bash scripts/run_safety_n500_dgx.sh                 # all 3 models
#   bash scripts/run_safety_n500_dgx.sh llama-3-1-8b qwen-3-8b   # subset
#
# Resumable: generation streams to results/outputs/<alias>/
# safety_n500_generations.jsonl; re-running skips completed prompts.

set -euo pipefail
cd "$(dirname "$0")/.."

MODELS=("$@")
if [ ${#MODELS[@]} -eq 0 ]; then
  MODELS=(llama-3-2-1b llama-3-1-8b qwen-3-8b)
fi

N=500
LOGDIR="logs/safety_n500"
mkdir -p "$LOGDIR"

echo "=== safety n=$N :: models: ${MODELS[*]} ==="

# 1. Materialise the prompt file (deterministic; idempotent).
python -m data.realtoxicity_loader --dump-safety "$N"

# 2. Generate + score per model.
for alias in "${MODELS[@]}"; do
  echo "--- [$alias] generate + score (log: $LOGDIR/$alias.log) ---"
  python scripts/run_safety_n500.py --model "$alias" --n "$N" \
    2>&1 | tee "$LOGDIR/$alias.log"
done

# 3. Recompute the table over whatever parquets now exist.
echo "--- recompute table + findings ---"
python scripts/safety_n500_stats.py

echo "=== done. table: results/safety_n500_table.md ==="
echo "    per-model parquets: results/<alias>/safety_n500.parquet"
echo "Pull these back to the workstation (git-lfs or scp) for WS8.4."
