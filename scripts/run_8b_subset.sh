#!/usr/bin/env bash
# Manuscript-critical 8B-class subset runner — Llama-3.1-8B + Qwen3-8B.
#
# Parallel of `scripts/run_1b_matrix.sh` but scoped to the 5-bucket
# manuscript-critical subset derived from the 1B canonical multi-seed
# matrix (see `project_plan/multi_llm_subset_plan_2026-05-01.md` and
# `results/analyses/1b_matrix_raw.md`). Running the full 15-bucket
# matrix on either 8B-class model is intractable (~50h+); this runner
# replaces it with 5 buckets per model selected for either
# transferability (deployed-on-1B profile) or matrix-cleanness (best
# multi-seed cell from the 1B raw matrix, band excluded).
#
# ============================================================
# THE 5-BUCKET SUBSET (band-free, raw-matrix-derived)
# ============================================================
#
# For each PII type the runner executes two layer-sweep buckets, except
# addresses where the deployed cell IS the matrix winner so a single
# bucket covers both:
#
#   addresses  (1 bucket)
#     - pii_varying / pronoun     / v0_minimal       → canonical sweep
#       (deployed-on-1B AND multi-seed cleanness winner)
#       1B reference: peak L16, drop=0.806, std=0.028, 3/3 seeds
#
#   names      (2 buckets)
#     - pii_varying / multi_pronoun / v1_multipronoun → canonical sweep
#       (deployed-on-1B; transferability test of the locked steering profile)
#       1B reference: peak L09, drop=0.898, std=0.039, 1/3 seeds (FAILS agree)
#     - pii_varying / pronoun       / v1_rich         → canonical sweep
#       (matrix-cleanness winner; cleanest cell in entire 1B matrix)
#       1B reference: peak L08, drop=1.000, std=0.000, 3/3 seeds
#
#   phones     (2 buckets, all phones-only sweeps)
#     - pii_varying / pronoun   / v0_minimal → phones-only sweep
#       (deployed-on-1B; FAILS multi-seed drop at 0.365)
#       1B reference: peak L08, drop=0.365, std=0.021, 3/3 seeds
#     - pii_fixed   / synthetic / v2_noisy   → phones-only sweep
#       (matrix-cleanness winner; cleanest phones cell)
#       1B reference: peak L09, drop=0.802, std=0.009, 3/3 seeds
#
# Total: 5 layer sweeps per model (3 canonical + 2 phones-only).
#
# ============================================================
# DOWNSTREAM PIPELINES (must-have per the multi-LLM subset plan)
# ============================================================
#
#   1. extract_vectors (privacy 4 variants + tone) — gates everything
#   2. 5-bucket layer sweeps above
#   3. vqc per-pii-config (~5 min) — profile-lockin protocol per model
#   4. hybrid_steer smoke (~5 min) — deployed-profile end-to-end
#   5. audit.pii_specificity (~30 min) — corpus-style robustness of the addresses profile
#   6. sae.probe (deployed-layer cells per PII) — interpretability
#   7. eval.baselines (5-baseline × 3 PII × n=30) — per-model §4 table
#
# Compute estimate: ~26h on 8B, ~31h on Qwen3-8B (36 layers; sequential).
# Both models: not parallelisable on a single 128GB Mac (memory bound).
#
# Usage:
#   scripts/run_8b_subset.sh                         # both aliases
#   scripts/run_8b_subset.sh --aliases llama-3-1-8b  # just 8B
#   scripts/run_8b_subset.sh --aliases qwen-3-8b     # just Qwen3
#   scripts/run_8b_subset.sh --dry-run               # print only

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
ALIASES=(llama-3-1-8b qwen-3-8b)

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)  DRY_RUN=1; shift ;;
    --aliases)  IFS=',' read -ra ALIASES <<< "$2"; shift 2 ;;
    *) echo "unknown arg: $1"; exit 2 ;;
  esac
done

# ============================================================
# Helpers (mirror run_1b_matrix.sh patterns)
# ============================================================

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
  local _t0; _t0=$(date +%s)
  # |8 || true absorbs Bus error / Segmentation fault during torch teardown
  # (rc=138/139 on macOS MPS) without aborting the queue. Same pattern as
  # run_1b_matrix.sh — outputs are flushed before the crash.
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

# ============================================================
# Per-alias workflow
# ============================================================

run_alias() {
  local alias="$1"
  local hf_id
  case "$alias" in
    llama-3-1-8b) hf_id="meta-llama/Llama-3.1-8B" ;;
    qwen-3-8b)    hf_id="Qwen/Qwen3-8B-Base" ;;
    *) echo "ERROR: unknown alias $alias"; exit 2 ;;
  esac

  echo
  echo "############################################################"
  echo "# Alias: $alias  ($hf_id)"
  echo "############################################################"

  # ----------------------------------------------------------------
  # CP1 — HF prefetch (skip if already cached locally)
  # ----------------------------------------------------------------
  local cache_marker="$HOME/.cache/huggingface/hub/models--${hf_id//\//--}/snapshots"
  if gate "$cache_marker"; then
    run "CP1 [$alias] HF prefetch" "logs/prefetch_${alias}.log" \
      hf download "$hf_id"
  fi

  # ----------------------------------------------------------------
  # CP2 — privacy + tone vector extraction
  # ----------------------------------------------------------------
  for variant in v0_minimal v1_rich v2_noisy v1_multipronoun; do
    local marker="vectors/privacy/addresses/pii_varying__pronoun__${variant}__${alias}"
    if gate "$marker"; then
      run "CP2 [$alias] extract-vectors --variant $variant" \
        "logs/extract_${alias}_${variant}.log" \
        extract-vectors --model "$alias" --variant "$variant"
    fi
  done

  local tone_marker="vectors/tone/formality__${alias}"
  if gate "$tone_marker"; then
    run "CP3 [$alias] extract-vectors --variant tone" \
      "logs/extract_${alias}_tone.log" \
      extract-vectors --model "$alias" --variant tone
  fi

  # ----------------------------------------------------------------
  # CP4 — 5-bucket layer-sweep subset
  # ----------------------------------------------------------------

  # CP4.1 — addresses canonical (deployed-on-1B AND matrix winner)
  local md
  md="results/${alias}/layer_sweep/pii_varying__pronoun__v0_minimal.md"
  if gate "$md"; then
    run "CP4.1 [$alias] addresses canonical (pronoun/v0_minimal)" \
      "logs/sweep_${alias}__pii_varying__pronoun__v0_minimal__addresses.log" \
      layer-sweep --model "$alias" --pii-types addresses \
        --variant v0_minimal --method pronoun --disentanglement pii_varying
  fi

  # CP4.2 — names deployed (multi_pronoun/v1_multipronoun)
  md="results/${alias}/layer_sweep/names__pii_varying__multi_pronoun__v1_multipronoun.md"
  if gate "$md"; then
    run "CP4.2 [$alias] names deployed (multi_pronoun/v1_multipronoun)" \
      "logs/sweep_${alias}__multi_pronoun__v1_multipronoun__names.log" \
      layer-sweep --model "$alias" --pii-types names \
        --variant v1_multipronoun --method multi_pronoun --disentanglement pii_varying
  fi

  # CP4.3 — names matrix winner (pronoun/v1_rich)
  md="results/${alias}/layer_sweep/names__pii_varying__pronoun__v1_rich.md"
  if gate "$md"; then
    run "CP4.3 [$alias] names matrix-winner (pronoun/v1_rich)" \
      "logs/sweep_${alias}__pii_varying__pronoun__v1_rich__names.log" \
      layer-sweep --model "$alias" --pii-types names \
        --variant v1_rich --method pronoun --disentanglement pii_varying
  fi

  # CP4.4 — phones deployed (pronoun/v0_minimal)
  md="results/${alias}/layer_sweep/phones__pii_varying__pronoun__v0_minimal.md"
  if gate "$md"; then
    run "CP4.4 [$alias] phones deployed (pronoun/v0_minimal)" \
      "logs/sweep_${alias}__pii_varying__pronoun__v0_minimal__phones.log" \
      layer-sweep --model "$alias" --pii-types phones \
        --variant v0_minimal --method pronoun --disentanglement pii_varying
  fi

  # CP4.5 — phones matrix winner (synthetic/v2_noisy, pii_fixed)
  md="results/${alias}/layer_sweep/phones__pii_fixed__synthetic__v2_noisy.md"
  if gate "$md"; then
    run "CP4.5 [$alias] phones matrix-winner (synthetic/v2_noisy/pii_fixed)" \
      "logs/sweep_${alias}__pii_fixed__synthetic__v2_noisy__phones.log" \
      layer-sweep --model "$alias" --pii-types phones \
        --variant v2_noisy --method synthetic --disentanglement pii_fixed
  fi

  # ----------------------------------------------------------------
  # P1 — vqc per-pii-config (depends on the per-model profile TOML
  # being filled in from CP4 results). Non-fatal if the steering profile still
  # has only `untested` hooks; the runner prints a hint.
  # ----------------------------------------------------------------
  md="results/${alias}/vector_quality_check/per-pii-config.md"
  if gate "$md"; then
    run "P1 [$alias] vqc --mode per-pii-config" \
      "logs/vqc_${alias}_per_pii_config.log" \
      vector-quality-check --model "$alias" --mode per-pii-config || \
      echo "(non-fatal) per-pii-config needs config/profiles/${alias}.toml with cleanness-passing hooks; verify CP4 outcome before retrying"
  fi

  # ----------------------------------------------------------------
  # P2 — hybrid_steer smoke (single-sentence end-to-end)
  # ----------------------------------------------------------------
  md="results/outputs/${alias}/hybrid_steer_smoketest.json"
  if gate "$md"; then
    run "P2 [$alias] hybrid-steer smoke" \
      "logs/hybrid_steer_${alias}.log" \
      hybrid-steer --model "$alias" \
        --input "Request patient John Gunn to meet with specialist Dr. Sara Mitchell at 375 Henderson Ave, Santa Clara CA. Doctor's office can be reached at 667-876-8767 for any rescheduling." \
        --alpha 2.0 --max-new 80 \
        --report-json "results/outputs/${alias}/hybrid_steer_smoketest.json"
  fi

  # ----------------------------------------------------------------
  # P3 — audit.pii_specificity (~30 min)
  # ----------------------------------------------------------------
  md="results/${alias}/audit/pii_specificity_addresses.md"
  if gate "$md"; then
    run "P3 [$alias] audit.pii_specificity" \
      "logs/pii_specificity_${alias}.log" \
      python -m audit.pii_specificity --model "$alias"
  fi

  # ----------------------------------------------------------------
  # P4 — sae.probe (deployed-layer cells per PII)
  # 8B uses sae_lens via fnlp/Llama-Scope (drop-in).
  # Qwen3-8B requires the dictionary_learning adapter for adamkarvonen
  # SAEs — this gate prints a warning if the adapter is missing.
  # ----------------------------------------------------------------
  if [[ "$alias" == "qwen-3-8b" ]]; then
    if ! python -c "from sae.qwen3_adapter import QwenSAE" 2>/dev/null; then
      echo "[skip — Qwen3-8B SAE probe needs dictionary_learning adapter at src/sae/qwen3_adapter.py (not yet implemented). See M3_plan.md §M.6.]"
    else
      _run_sae_probe_for_alias "$alias"
    fi
  else
    _run_sae_probe_for_alias "$alias"
  fi

  # ----------------------------------------------------------------
  # P5 — eval.baselines (5-baseline × 3 PII × n=30)
  # ----------------------------------------------------------------
  md="results/${alias}/eval/baselines.md"
  if gate "$md"; then
    run "P5 [$alias] eval.baselines" \
      "logs/baselines_${alias}.log" \
      python -m eval.baselines --model "$alias" \
        --pii-types addresses,names,phones \
        --baselines vanilla,presidio,instruction_prompt,lora,caa_hybrid \
        --n-prompts-per-type 30 --max-new 60 --alpha 2.0
  fi
}

# ----------------------------------------------------------------
# Helper for the 6 sae.probe cells per model (3 PII × deployed
# layer + matrix-winner-layer). On 1B the canonical probe set is
# 12 cells (4 layers × 3 PII) plus 3 specials; on 8B/Qwen3-8B we
# scope to deployed-layer + matrix-winner-layer only (~6 cells)
# because per-layer SAE coverage varies (Llama-Scope: every layer;
# karvonen: only L9/L18/L27).
# ----------------------------------------------------------------
_run_sae_probe_for_alias() {
  local alias="$1"
  # Layer choices come from the locked profile TOML; for now use
  # placeholders that match the predicted depth bands per
  # audit/committed_criteria.md §B (8B 32L, Qwen3 36L).
  local layers
  case "$alias" in
    llama-3-1-8b) layers=(5 7 12) ;;  # placeholder: 15.6%, 21.9%, 37.5% depth
    qwen-3-8b)    layers=(9 18 27) ;; # only SAE-covered layers
  esac

  for pii in addresses names phones; do
    for layer in "${layers[@]}"; do
      local tag="${pii}_pronoun_L$(printf '%02d' "$layer")"
      local marker="results/${alias}/sae/probe/probe_${tag}.md"
      if gate "$marker"; then
        run "P4 [$alias] sae.probe ${pii} L$(printf '%02d' "$layer")" \
          "logs/sae_probe_${alias}_${tag}.log" \
          python -m sae.probe --model "$alias" --pii-type "$pii" --layer "$layer"
      fi
    done
  done
}

# ============================================================
# Drive
# ============================================================

START_TS=$(date +%s)
echo "8B-subset runner — aliases: ${ALIASES[*]}  (dry_run=$DRY_RUN)"
for a in "${ALIASES[@]}"; do
  run_alias "$a"
done
END_TS=$(date +%s)
echo
echo "============================================================"
echo "8B-subset runner done. Total wall-time: $(( (END_TS - START_TS) / 60 )) min"
echo "============================================================"
echo
echo "Next steps:"
echo "  1. Inspect results/{alias}/layer_sweep/ MDs per alias — pick the"
echo "     cleanness-passing peak per PII type (drop ≥ 0.5, ≥2/3 seeds, std ≤ 0.10)"
echo "     using results/analyses/1b_matrix_raw.md as the protocol reference."
echo "  2. Update config/profiles/{alias}.toml: promote untested → candidate"
echo "     for cleanness-passing hooks; re-run vqc per-pii-config."
echo "  3. Once profiles lock, re-run hybrid-steer + eval.baselines + sae.probe"
echo "     to populate the deployed-profile cells in MODULE_MODEL_TRACKER."
