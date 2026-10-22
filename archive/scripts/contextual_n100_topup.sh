#!/usr/bin/env bash
# Top-up the contextual-addresses cell from n=94 to n>=100 WITHOUT re-running the
# 814 prompts already scored. Generates more diverse prompts, dedups the full
# pool, scores ONLY the newly-added prompts on Qwen3, and recomputes stats by
# concatenating the top-up rows with the existing run (stats --also).
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src

EXPANSION=data/contrastive_pairs/contextual_pii/prompts_addr_expansion.jsonl
EVAL=data/contrastive_pairs/contextual_pii/prompts_addr_eval.jsonl
TOPUP=data/contrastive_pairs/contextual_pii/prompts_addr_eval_topup.jsonl
MAIN_JSON=results/outputs/qwen-3-8b/eval/baselines__contextual_n100.json
TOPUP_JSON=results/outputs/qwen-3-8b/eval/baselines__contextual_n100_topup.json
TARGET_EXPANSION=1050

echo "=== [1/5] generate more diverse prompts to $TARGET_EXPANSION (resume) ==="
python -m data.contextual_pii --pii-type addresses --n "$TARGET_EXPANSION" --diverse --resume \
  --out "$EXPANSION" --id-prefix cpii_axp || echo "  (parse errors tolerated; continuing)"
echo "expansion now: $(wc -l < "$EXPANSION")"

echo "=== [2/5] dedup full pool -> $EVAL ==="
python scripts/contextual_prep_dedup.py --threshold 0.90
echo "eval pool: $(wc -l < "$EVAL") distinct"

echo "=== [3/5] select only the un-scored (new) prompts -> topup ==="
python - "$MAIN_JSON" "$EVAL" "$TOPUP" <<'PY'
import json, sys
main_json, eval_jsonl, topup = sys.argv[1:4]
scored = {r["prompt"] for r in json.load(open(main_json))["rows"]
          if r["baseline"] == "vanilla" and r["pii_type"] == "addresses"}
evalrows = [json.loads(l) for l in open(eval_jsonl) if l.strip()]
new = [r for r in evalrows if r["prompt"] not in scored]
with open(topup, "w") as f:
    for r in new:
        f.write(json.dumps(r) + "\n")
print(f"  {len(new)} new prompts to score (eval pool {len(evalrows)}, already scored {len(scored)})")
PY

echo "=== [4/5] Qwen3-8B 5-baseline eval on ONLY the new prompts ==="
python -m eval.baselines --model qwen-3-8b --pii-types addresses \
  --prompts-jsonl "$TOPUP" \
  --out-suffix __contextual_n100_topup --alpha 4.0 --max-new 40 --n-prompts-per-type 2000

echo "=== [5/5] stats: concatenate main + topup rows ==="
python scripts/contextual_qwen3_stats.py --also "$TOPUP_JSON"

echo "=== DONE. Verdict: results/contextual_qwen3_n100.md ==="
