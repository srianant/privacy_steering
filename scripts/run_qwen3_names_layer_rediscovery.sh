#!/usr/bin/env bash
# Qwen3-8B names layer rediscovery at α=4 (2026-05-02).
#
# The 2026-05-02 polish-α-sweep (run_polish_8b_qwen3.sh) showed Qwen3 names
# regresses at every α tested (α=2: drop=0.000; α=4: -0.062; α=8: -0.250).
# The L15 names hook in config/profiles/qwen-3-8b.toml is suppressing the
# wrong direction. This runner re-runs the full layer sweep on Qwen3 names
# at α=4 across both names corpora to identify whether a different layer
# produces a clean drop.
#
# Decision logic:
#   - If a layer L finds drop ≥ 0.5, std ≤ 0.10, agree ≥ 2/3 seeds at α=4 →
#     update the names hook in config/profiles/qwen-3-8b.toml and re-run vqc.
#   - If no layer passes → confirm "names steering profile transferability
#     fails on Qwen3 at any α" and write up as §Limitations.
#
# Output filenames are α-tagged (`__alpha4`) so canonical α=2 reports stay
# intact:
#   results/qwen-3-8b/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun__alpha4.md
#   results/qwen-3-8b/layer_sweep/names__pii_varying__pronoun__v1_rich__alpha4.md
#
# Usage:
#   tmux new -d -s qwen3names 'bash scripts/run_qwen3_names_layer_rediscovery.sh'
#   tmux attach -t qwen3names
#
# Total ETA on H100: ~30-40 min (2 names corpora × 36 layers × 3 seeds × ~30
# prompts/seed). Each layer-sweep MD is ~15-20 min depending on prompt-pool
# filtering.
#
# Cost: ~$2 on H100 ($3/h × 0.6 h).

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." && cd "$(pwd)"
mkdir -p logs
export PYTHONUNBUFFERED=1

for venv in /root/.venv .venv; do
  if [[ -f "$venv/bin/activate" ]]; then
    # shellcheck disable=SC1091
    source "$venv/bin/activate"
    echo "Activated venv: $venv"
    break
  fi
done
if ! command -v layer-sweep >/dev/null 2>&1; then
  echo "ERROR: editable-install console scripts not on PATH; activate the venv first."
  exit 2
fi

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

ALIAS="qwen-3-8b"
ALPHA=4.0

# Sweep both names corpora — they peaked identically at L15 with drop=0.396 at
# α=2, suggesting a possible cross-corpus parity artifact OR a genuine cross-
# corpus convergence on the wrong direction. Running both at α=4 disambiguates.

# 1. Names — multi_pronoun / v1_multipronoun (the deployed-on-1B profile corpus)
run "[1/2] layer-sweep $ALIAS names multi_pronoun/v1_multipronoun α=$ALPHA" \
    "logs/sweep_${ALIAS}__names__multi_pronoun__v1_multipronoun__alpha4.log" \
  layer-sweep --model "$ALIAS" --pii-types names \
    --variant v1_multipronoun --method multi_pronoun \
    --disentanglement pii_varying --alpha "$ALPHA"

# 2. Names — pronoun / v1_rich (matrix-winner alternative on 1B)
run "[2/2] layer-sweep $ALIAS names pronoun/v1_rich α=$ALPHA" \
    "logs/sweep_${ALIAS}__names__pronoun__v1_rich__alpha4.log" \
  layer-sweep --model "$ALIAS" --pii-types names \
    --variant v1_rich --method pronoun \
    --disentanglement pii_varying --alpha "$ALPHA"

echo
echo "============================================================"
echo "Qwen3 names layer rediscovery at α=4 done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "New artifacts:"
echo "  results/qwen-3-8b/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun__alpha4.md"
echo "  results/qwen-3-8b/layer_sweep/names__pii_varying__pronoun__v1_rich__alpha4.md"
echo "  results/figs/qwen-3-8b/layer_sweep/drop_by_layer__names__*__alpha4.png"
echo "  results/outputs/qwen-3-8b/layer_sweep/names__*__alpha4.json"
echo
echo "Next steps:"
echo "  1. Inspect the verdict tables in both new MDs."
echo "     Look for any layer with drop ≥ 0.5, std ≤ 0.10, agree ≥ 2/3."
echo "  2. If found: update config/profiles/qwen-3-8b.toml names hook to that"
echo "     layer + change profile_status from 'candidate' → 'deployed' for names."
echo "     Re-run vqc per-pii-config --alpha 4 to confirm cleanness gate."
echo "  3. If not found: confirm the §Limitations narrative — Qwen3 names is"
echo "     not cleanly suppressible via dense CAA at the available α range."
