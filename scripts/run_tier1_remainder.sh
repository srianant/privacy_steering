#!/usr/bin/env bash
# Tier 1 remainder runner — closes the 3 manuscript-strengthening items
# from project_plan/pending_future_work_limitations.md that DON'T require
# a profile-lock decision (those are 1.4, the Qwen3 names α=4 rediscovery,
# in run_qwen3_names_layer_rediscovery.sh).
#
# Items chained, sequentially, for both 8B and Qwen3-8B:
#   1.1 tone_alpha_sweep      — multi-LLM replication of the 1B PII-contamination story
#   1.2 orthogonalize         — multi-LLM replication of the audit's "deployment-time
#                                denoising" reframe
#   1.3 sae.feature_ablation  — closes the loop on sae.probe interpretability
#
# Total ETA on H100: ~3 h; cost ~$9 ($3/h × 3 h).
#
# Usage:
#   tmux new -d -s tier1 'bash scripts/run_tier1_remainder.sh'
#   tmux attach -t tier1
#
# IMPORTANT — code prerequisites
# ==============================
# As of 2026-05-03, the three modules below are NOT multi-LLM ready:
#   - src/pipelines/tone_alpha_sweep.py  : imports MODEL_ID, no --model flag
#   - src/pipelines/orthogonalize.py     : has argparse but no --model flag
#   - src/sae/feature_ablation.py        : library module, no CLI at all
#
# This runner shells out to the console-script form of each
# (tone-alpha-sweep, orthogonalize, sae-feature-ablation) and passes
# --model {alias}. If a tool doesn't support --model yet, the run will
# fail at the argparse layer; the runner detects the failure (rc != 0)
# and prints a clear refactor-needed message instead of silently
# producing no output (the |8 || true pattern absorbs rc but we grep
# the log to verify each step actually wrote its expected output).
#
# Refactor cost estimates (per project_plan/pending_future_work_limitations.md):
#   tone_alpha_sweep    ~30 min
#   orthogonalize       ~45 min
#   sae.feature_ablation ~45 min  (needs new CLI module + entry point)
#
# After refactors land, this runner runs unmodified.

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

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  local expect_artifact="$1"; shift
  echo
  echo "============================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "============================================================"
  echo "cmd: $*"
  local _t0; _t0=$(date +%s)
  "$@" 2>&1 | tee "$logfile" || true
  local elapsed=$(( $(date +%s) - _t0 ))
  echo "elapsed: ${elapsed}s"

  # Verify expected artifact landed (catches silent failures the |8 || true
  # absorbs — particularly important for these modules where --model
  # support is still pending).
  if [[ -n "$expect_artifact" && ! -e "$expect_artifact" ]]; then
    echo "  ⚠ expected artifact missing: $expect_artifact"
    echo "    likely cause: CLI doesn't support --model flag yet (refactor needed)"
    echo "    see log:      $logfile"
    # Don't exit — keep going so we accumulate as much status as possible.
  fi
}

ALIASES=(llama-3-1-8b qwen-3-8b)

# ----------------------------------------------------------------
# 1.1 — tone_alpha_sweep on each non-default alias
# ----------------------------------------------------------------
# Replicates the 1B Phase-1.2 study: per-PII-type tone vector × α sweep
# with cleanness criteria (judge shift ≥ 1.0, PII count = 0, max 4-gram
# rep-rate < 0.15). Manuscript: §Limitations / §Future Work tone paragraph
# gets 8B + Qwen3 evidence on whether the 1B PII-contamination story
# replicates at scale.
for ALIAS in "${ALIASES[@]}"; do
  run "[1.1] tone-alpha-sweep $ALIAS" \
      "logs/tone_alpha_sweep_${ALIAS}.log" \
      "results/${ALIAS}/eval/tone_alpha_sweep.md" \
    tone-alpha-sweep --model "$ALIAS"
done

# ----------------------------------------------------------------
# 1.2 — orthogonalize on each non-default alias
# ----------------------------------------------------------------
# Replicates the 1B per-cell + joint-subspace orthogonalization study.
# Manuscript: §6 audit reframe gets multi-LLM data — does the
# "deployment-time denoising" framing replicate, or does superposition
# emerge at scale?
for ALIAS in "${ALIASES[@]}"; do
  run "[1.2] orthogonalize $ALIAS" \
      "logs/orthogonalize_${ALIAS}.log" \
      "results/${ALIAS}/eval/privacy_orthogonalization.md" \
    orthogonalize --model "$ALIAS"
done

# ----------------------------------------------------------------
# 1.3 — sae.feature_ablation on each non-default alias
# ----------------------------------------------------------------
# Causal interpretability: are the top-k SAE features at the deployed-profile
# layer responsible for the OOD drop? sae.probe outputs are already on disk
# from the recovery queue (9 cells × 2 models). Ablation reads the cached
# features, zeroes them in the residual stream, measures Δ-drop.
#
# Note: 8B uses Llama-Scope (per-layer); Qwen3 uses karvonen at L09/L18/L27.
# The ablation script must dispatch to the correct SAE source per alias —
# part of the 1.3 refactor.
for ALIAS in "${ALIASES[@]}"; do
  run "[1.3] sae-feature-ablation $ALIAS" \
      "logs/sae_feature_ablation_${ALIAS}.log" \
      "results/${ALIAS}/sae/feature_ablation.md" \
    sae-feature-ablation --model "$ALIAS"
done

echo
echo "============================================================"
echo "Tier 1 remainder done — $(date +'%H:%M:%S')"
echo "============================================================"
echo "Expected artifacts (one per alias × per item):"
for ALIAS in "${ALIASES[@]}"; do
  echo "  $ALIAS:"
  for f in \
    "results/${ALIAS}/eval/tone_alpha_sweep.md" \
    "results/${ALIAS}/eval/privacy_orthogonalization.md" \
    "results/${ALIAS}/sae/feature_ablation.md"; do
    if [[ -e "$f" ]]; then echo "    ✓ $f"; else echo "    ✗ $f (missing)"; fi
  done
done
echo
echo "If any are missing, the underlying module needs a --model refactor."
echo "Refactor checklist: project_plan/pending_future_work_limitations.md §Tier 1."
