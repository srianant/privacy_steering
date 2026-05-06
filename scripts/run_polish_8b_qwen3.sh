#!/usr/bin/env bash
# Tier 2 polish + Qwen3 alpha sweep (2026-05-02).
#
# Runs four pieces sequentially for both Llama-3.1-8B and Qwen3-8B:
#   1. pipelines.sanity_check (--model flag added 2026-05-02)
#   2. pipelines.steer        (single-hook smoke per profile addresses-Hook #1)
#   3. vqc per-pii-config at α=4 (Qwen3 only — alpha-sweep upgrade attempt)
#   4. vqc per-pii-config at α=8 (Qwen3 only — alpha-sweep upgrade attempt)
#
# The Qwen3 α-sweep tries to find an α where the candidate steering-profile
# cells clear the cleanness gate (drop ≥ 0.5). Current α=2.0 produced names
# L15 drop=0.396, addresses L06 drop=0.253, phones L03 drop=0.158. If higher
# α lifts any cell over 0.5, we upgrade `config/profiles/qwen-3-8b.toml`
# to profile_status = "deployed" in a follow-up commit.
#
# Usage:
#   tmux new -d -s polish 'bash scripts/run_polish_8b_qwen3.sh'
#   tmux attach -t polish
#
# Total ETA on H100: ~30 min
#   - sanity_check × 2 models   ≈ 6 min
#   - steer × 2 models          ≈ 4 min
#   - Qwen3 vqc α=4 + α=8       ≈ 10 min
#   - load/unload model overhead ≈ 10 min

set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." && cd "$(pwd)"
mkdir -p logs results/outputs
export PYTHONUNBUFFERED=1

for venv in /root/.venv .venv; do
  if [[ -f "$venv/bin/activate" ]]; then
    # shellcheck disable=SC1091
    source "$venv/bin/activate"
    echo "Activated venv: $venv"
    break
  fi
done
if ! command -v sanity-check >/dev/null 2>&1; then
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

ALIASES=(llama-3-1-8b qwen-3-8b)

# ----------------------------------------------------------------
# Tier 2 polish — sanity_check + steer for each alias
# ----------------------------------------------------------------

for ALIAS in "${ALIASES[@]}"; do
  echo
  echo "############################################################"
  echo "# Polish: $ALIAS"
  echo "############################################################"

  # Pick the steering profile addresses Hook #1 layer for the steer smoke.
  # 8B addresses L05 (deployed); Qwen3 addresses L06 (candidate).
  case "$ALIAS" in
    llama-3-1-8b) ADDR_LAYER=5 ;;
    qwen-3-8b)    ADDR_LAYER=6 ;;
    *) echo "unknown alias $ALIAS"; exit 2 ;;
  esac
  ADDR_VEC="vectors/privacy/addresses/pii_varying__pronoun__v0_minimal__${ALIAS}/layer_$(printf '%02d' "$ADDR_LAYER")_norm.pt"

  # 1. sanity_check
  run "[sanity_check] $ALIAS" "logs/sanity_check_${ALIAS}.log" \
    sanity-check --model "$ALIAS" --corpus-variant v1_rich

  # 2. steer (single-hook smoke at profile addresses Hook #1 layer)
  run "[steer] $ALIAS  addresses Hook #1 (L${ADDR_LAYER})" "logs/steer_${ALIAS}.log" \
    steer --model "$ALIAS" \
      --vec "$ADDR_VEC" \
      --layer "$ADDR_LAYER" \
      --alpha 2.0 --max-new 80 \
      --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at 667-876-8767 for any rescheduling." \
      --report-json "results/outputs/${ALIAS}/steer_smoketest_addresses_L$(printf '%02d' "$ADDR_LAYER").json"
done

# ----------------------------------------------------------------
# Qwen3 α-sweep — does any α push the candidate profile over the cleanness gate?
# ----------------------------------------------------------------

echo
echo "############################################################"
echo "# Qwen3 α-sweep — vqc per-pii-config at α=4, α=8"
echo "############################################################"
echo "Goal: find an α where Qwen3 candidate hooks (addresses L06, names L15,"
echo "phones L03) clear drop ≥ 0.5 cleanness gate. If yes, upgrade profile to"
echo "profile_status = \"deployed\" in a follow-up commit."

# vqc per-pii-config now accepts --alpha (added 2026-05-02). The α-tagged output
# files (per-pii-config__alpha4.md, per-pii-config__alpha8.md) sit alongside the
# standard-α report so the manuscript can cite all three.

for ALPHA in 4.0 8.0; do
  ALPHA_TAG=$(printf '%.0f' "$ALPHA")
  run "[vqc α=${ALPHA}] qwen-3-8b per-pii-config" \
      "logs/vqc_qwen-3-8b_alpha${ALPHA_TAG}.log" \
    vector-quality-check --model qwen-3-8b --mode per-pii-config --alpha "$ALPHA"
done

# Also probe via hybrid-steer for end-to-end qualitative inspection (different
# from cleanness verdict — shows the actual generated text at higher α).
for ALPHA in 4.0 8.0; do
  ALPHA_TAG=$(printf '%.0f' "$ALPHA")
  run "[hybrid-steer α=${ALPHA}] qwen-3-8b 3-hook profile" \
      "logs/hybrid_steer_qwen-3-8b_alpha${ALPHA_TAG}.log" \
    hybrid-steer --model qwen-3-8b \
      --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at 667-876-8767 for any rescheduling." \
      --alpha "$ALPHA" --max-new 80 \
      --report-json "results/outputs/qwen-3-8b/hybrid_steer_smoketest_alpha${ALPHA_TAG}.json"
done

echo
echo "============================================================"
echo "Polish + Qwen3 α-sweep done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "New artifacts:"
echo "  results/{llama-3-1-8b,qwen-3-8b}/eval/sanity_check.md"
echo "  results/outputs/{llama-3-1-8b,qwen-3-8b}/steer_smoketest_*.json"
echo "  results/outputs/qwen-3-8b/hybrid_steer_smoketest_alpha{4,8}.json"
echo
echo "Next: inspect the α=4/α=8 hybrid_steer JSONs. If output produces"
echo "few or zero LOCATION/PERSON/PHONE_NUMBER entities at α=4, propose"
echo "α=4 as the deployed-α for Qwen3 and re-run vqc per-pii-config to"
echo "confirm cleanness gate passes; then upgrade profile TOML."
