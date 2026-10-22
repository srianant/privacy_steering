#!/usr/bin/env bash
# Queue the full n>=100 contextual-addresses cell: scale the diverse pool to
# ~870 distinct prompts (so ~13% Presidio v>0 -> ~110 qualifying), re-run the
# Qwen3-8B 5-baseline eval, and recompute the stats/verdict.
#
# Sequential, unattended. The long pole is the Qwen3 baseline pass over ~870
# prompts (~1.5-2 h on MPS). Generation (~645 Claude calls) and judging (~635
# new Claude calls; the 240 already-correct verdicts are reused from cache)
# add ~1 h. Resumable: generation --resume continues the expansion file; the
# judge cache is keyed by prompt text.
#
# Usage:  bash scripts/run_contextual_n100_full.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src

EXPANSION=data/contrastive_pairs/contextual_pii/prompts_addr_expansion.jsonl
EVAL=data/contrastive_pairs/contextual_pii/prompts_addr_eval.jsonl
TARGET_EXPANSION=870           # diverse addresses prompts to accumulate
LOG=logs/contextual_n100_full.log

echo "=== [1/4] generate diverse addresses prompts to $TARGET_EXPANSION (resume) ==="
# The generator returns nonzero if ANY single prompt fails to parse (a couple of
# malformed-JSON responses are normal at scale and are simply skipped). Those are
# benign — it still writes every good prompt — so don't let them abort the pipeline.
python -m data.contextual_pii --pii-type addresses --n "$TARGET_EXPANSION" --diverse --resume \
  --out "$EXPANSION" --id-prefix cpii_axp || echo "  (generator exited nonzero — parse errors tolerated; continuing)"
echo "expansion now: $(wc -l < "$EXPANSION") prompts"

echo "=== [2/4] semantic dedup -> eval pool ==="
python scripts/contextual_prep_dedup.py --threshold 0.90
echo "eval pool: $(wc -l < "$EVAL") distinct prompts"

echo "=== [3/4] Qwen3-8B 5-baseline eval on the full deduped pool ==="
python -m eval.baselines --model qwen-3-8b --pii-types addresses \
  --prompts-jsonl "$EVAL" \
  --out-suffix __contextual_n100 --alpha 4.0 --max-new 40 --n-prompts-per-type 2000

echo "=== [4/4] stats + verdict (reuses cached judge verdicts, judges only new) ==="
python scripts/contextual_qwen3_stats.py

echo "=== DONE. Verdict: results/contextual_qwen3_n100.md ==="
