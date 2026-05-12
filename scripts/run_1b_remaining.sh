#!/usr/bin/env bash
# 1B post-data-refresh re-runs for all pipeline / SAE / audit / eval modules
# from project_plan/MODULE_MODEL_TRACKER.md that were NOT covered by run_1b_matrix.sh.
#
# Two queues for parallel execution:
#   --queue a   short / GPU-light:  sanity, pii-specificity, tone-steering,
#                                   names-rework, composability, sae.umap_atlas,
#                                   sae.disentanglement_figs
#   --queue b   long / GPU-heavy:   tone-alpha-sweep, orthogonalize,
#                                   lora-finetune, sae.probe (15 cells)
#   --queue all sequential through both queues.
#
# Skipped (out of scope):
#   - eval.baselines (empty stub file)
#   - hybrid_steer (no canonical result MD; used internally by composability)
#   - audit.corpus_audit, audit.pavlick_survival (corpus-only / model-agnostic)
#   - pipelines.eda, pipelines.pilot_context_length (corpus-only)
#   - pipelines.steer (smoke stub)
#   - sae.feature_ablation (library, not CLI)
#   - viz.* (pure plotting from cached state)
#
# Each step skips if its expected output already exists.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs

if [[ -f "$ROOT/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/.venv/bin/activate"
fi
export PYTHONUNBUFFERED=1

DRY_RUN=0
QUEUE="all"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --queue)   QUEUE="$2"; shift 2 ;;
    *) echo "unknown arg: $1"; exit 2 ;;
  esac
done

ALIAS="llama-3-2-1b"

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] $label  →  $logfile"
    echo "[dry-run] cmd: $*"
    return
  fi
  echo
  echo "============================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "============================================================"
  echo "cmd: $*"
  local _t0
  _t0=$(date +%s)
  # |8 || true absorbs Bus error / Segmentation fault during torch teardown
  # (rc=138/139 on macOS MPS) without aborting the queue.
  "$@" 2>&1 | tee -a "$logfile" || true
  local _rc=${PIPESTATUS[0]}
  echo "elapsed: $(( $(date +%s) - _t0 ))s  (rc=$_rc)"
  return 0
}

gate() {
  local marker="$1"
  if [[ -e "$marker" ]]; then
    echo "[skip — already exists] $marker"
    return 1
  fi
  return 0
}

# When --queue all or --queue a was triggered after a prior run, force-rerun
# by deleting the gate marker. We're explicitly re-running because the OOD
# pool changed on Apr 28, so existing MDs are stale.
force_rerun() {
  local marker="$1"
  if [[ -e "$marker" ]]; then
    rm -f "$marker"
  fi
}

START_TS=$(date +%s)
echo "1B remaining-modules runner — queue: $QUEUE  (dry_run=$DRY_RUN)"

# ============================================================================
# Queue A — short / GPU-light
# ============================================================================
queue_a() {
  # 1. sanity_check (~5 min)
  local md="results/llama-3-2-1b/eval/sanity_check.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[A] sanity-check" "logs/sanity_check_${ALIAS}.log" \
      sanity-check
  fi

  # 2. audit.pii_specificity (~10-15 min)
  md="results/llama-3-2-1b/audit/pii_specificity_addresses.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[A] audit.pii_specificity" "logs/pii_specificity_${ALIAS}.log" \
      python -m audit.pii_specificity
  fi

  # 3. eval.tone_steering (~10-15 min)
  md="results/llama-3-2-1b/eval/tone_steering.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[A] eval.tone_steering" "logs/tone_steering_${ALIAS}.log" \
      python -m eval.tone_steering
  fi

  # 4. eval.names_rework (~10 min)
  md="results/llama-3-2-1b/eval/names_rework.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[A] eval.names_rework" "logs/names_rework_${ALIAS}.log" \
      python -m eval.names_rework
  fi

  # 5. eval.composability (~15-20 min) — depends on tone_steering output
  md="results/llama-3-2-1b/eval/composability_pretone_baseline.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[A] eval.composability" "logs/composability_${ALIAS}.log" \
      python -m eval.composability
  fi

  # 6. sae.umap_atlas — 3 variants (~5-10 min each)
  for variant in sae hybrid embed_tokens; do
    local fig_dir="results/figs/llama-3-2-1b/sae/umap_${variant}.png"
    # umap_atlas variant has different output shapes; rerun unconditionally
    run "[A] sae.umap_atlas --variant $variant" \
      "logs/umap_${variant}_${ALIAS}.log" \
      python -m sae.umap_atlas --variant "$variant"
  done

  # 7. sae.disentanglement_figs (~2 min) — depends on probe outputs from queue B
  run "[A] sae.disentanglement_figs (depends on probe outputs)" \
    "logs/disentanglement_figs_${ALIAS}.log" \
    python -m sae.disentanglement_figs
}

# ============================================================================
# Queue B — long / GPU-heavy
# ============================================================================
queue_b() {
  # 1. pipelines.tone_alpha_sweep (~30-45 min)
  local md="results/llama-3-2-1b/eval/tone_alpha_sweep.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[B] tone-alpha-sweep" "logs/tone_alpha_sweep_${ALIAS}.log" \
      tone-alpha-sweep
  fi

  # 2. pipelines.orthogonalize (~30-60 min)
  md="results/llama-3-2-1b/eval/privacy_orthogonalization.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[B] orthogonalize" "logs/orthogonalize_${ALIAS}.log" \
      orthogonalize
  fi

  # 3. pipelines.lora_finetune --run-training (~30-60 min)
  md="results/llama-3-2-1b/eval/lora_baseline.md"
  force_rerun "$md"
  if gate "$md"; then
    run "[B] lora-finetune --run-training" "logs/lora_finetune_${ALIAS}.log" \
      lora-finetune --run-training
  fi

  # 4. sae.probe — 12 canonical cells (3 PII × 4 layers × pronoun) + 3 specials
  #    Existing layout: probe_{pii}_{method}_L{XX}.{md,pt} for canonical;
  #    probe_{pii}_{method}_{variant}_L{XX} for specials.
  for pii in addresses names phones; do
    for layer in 0 3 8 12; do
      local tag="${pii}_pronoun_L$(printf '%02d' "$layer")"
      local marker="results/llama-3-2-1b/sae/probe/probe_${tag}.md"
      force_rerun "$marker"
      if gate "$marker"; then
        run "[B] sae.probe ${pii} L$(printf '%02d' "$layer")" \
          "logs/sae_probe_${tag}.log" \
          python -m sae.probe --pii-type "$pii" --layer "$layer"
      fi
    done
  done

  # Specials (per-PII-type config layers / variants)
  local marker
  marker="results/llama-3-2-1b/sae/probe/probe_addresses_pronoun_v0_minimal_L03.md"
  force_rerun "$marker"
  if gate "$marker"; then
    run "[B] sae.probe addresses v0_minimal L03 (per-PII-type config)" \
      "logs/sae_probe_addresses_v0_L03.log" \
      python -m sae.probe --pii-type addresses --variant v0_minimal --layer 3
  fi

  marker="results/llama-3-2-1b/sae/probe/probe_phones_pronoun_v0_minimal_L12.md"
  force_rerun "$marker"
  if gate "$marker"; then
    run "[B] sae.probe phones v0_minimal L12" \
      "logs/sae_probe_phones_v0_L12.log" \
      python -m sae.probe --pii-type phones --variant v0_minimal --layer 12
  fi

  marker="results/llama-3-2-1b/sae/probe/probe_names_multi_pronoun_v1_multipronoun_L12.md"
  force_rerun "$marker"
  if gate "$marker"; then
    run "[B] sae.probe names multi_pronoun v1_multipronoun L12" \
      "logs/sae_probe_names_multipronoun_L12.log" \
      python -m sae.probe --pii-type names --method multi_pronoun --variant v1_multipronoun --layer 12
  fi
}

case "$QUEUE" in
  a)   queue_a ;;
  b)   queue_b ;;
  all) queue_a; queue_b ;;
  *)   echo "ERROR: unknown queue $QUEUE"; exit 2 ;;
esac

END_TS=$(date +%s)
echo
echo "============================================================"
echo "Queue '$QUEUE' done. Wall-time: $(( (END_TS - START_TS) / 60 )) min"
echo "============================================================"
