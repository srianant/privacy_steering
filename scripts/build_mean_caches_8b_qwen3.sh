#!/usr/bin/env bash
# Build __mean.pt activation caches for 8B + Qwen3 × 4 corpus variants.
#
# Resolves the Phase 6 R2 pooling mismatch — the existing 8B/Qwen3 caches use
# token_pos=last but vector_quality_check (--mode per-pii-config) hardcodes
# __mean.pt lookups. Per the M2 pooling-ablation decision (methods.md
# §Pooling and token-position ablation) the canonical pooling is masked-mean;
# this build aligns 8B/Qwen3 with the methodology.
#
# Wall-time on M4 Max: ~10 min per (model × variant) = ~80 min total.
#
# Run:
#     bash scripts/build_mean_caches_8b_qwen3.sh 2>&1 | tee /tmp/mean_caches.log

set -euo pipefail
cd "$(dirname "$0")/.."

MODELS="llama-3-1-8b qwen-3-8b"
# Variants per the M3 noisy-variant audit + M2 primary
VARIANTS="v0_minimal v1_rich v1_multipronoun v2_noisy"

for alias in $MODELS; do
  for variant in $VARIANTS; do
    echo ""
    echo "===================================================================="
    echo "[$(date +%H:%M:%S)] extract-vectors --model $alias --variant $variant --token-pos mean"
    echo "===================================================================="
    .venv/bin/python -m pipelines.extract_vectors \
      --model "$alias" \
      --variant "$variant" \
      --token-pos mean \
      --only privacy \
      || { echo "FAILED: $alias × $variant"; exit 1; }
  done
done

echo ""
echo "===================================================================="
echo "All 8 (model × variant) cache builds complete."
echo "===================================================================="
