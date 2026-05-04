#!/usr/bin/env bash
# Tier 4.2 — names register-control + bootstrap CIs.
#
# Stress-tests whether the joint-subspace orthogonalisation headline
# ("v_names suppression collapses 1.000 -> 0.000 under joint-orth") is robust
# to swapping v_names from the deployed casual-style v1_multipronoun corpus
# for one extracted from the formal-style v0_minimal names corpus (same style
# template as the addresses corpus, eliminating the corpus-style asymmetry
# flagged in audit/data_audit.md).
#
# What this prints: the exact 3 commands (1B / 8B / Qwen3) to run on a GPU
# host. It does NOT execute them here (the orthogonalize pipeline needs a
# loaded backbone + tone-judge LLM client).
#
# Required vectors (already extracted; see vectors/privacy/names/...):
#   1B   : vectors/privacy/names/pii_varying__pronoun__v0_minimal/layer_12_norm.pt
#   8B   : vectors/privacy/names/pii_varying__pronoun__v0_minimal__llama-3-1-8b/layer_07_norm.pt
#   Qwen3: vectors/privacy/names/pii_varying__pronoun__v0_minimal__qwen-3-8b/layer_09_norm.pt
#
# If any of those are missing on a fresh checkout, regenerate via:
#   python -m pipelines.extract_vectors --model {alias} --only privacy --variant v0_minimal
# (the formal-style names corpus already exists at
#  data/contrastive_pairs/names/in_domain/pii_varying_v0_minimal.jsonl, 150 rows).

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

BOOTSTRAP_N=${BOOTSTRAP_N:-1000}

print_cmd () {
  local alias=$1 layer=$2
  local vec_dir
  if [[ "$alias" == "llama-3-2-1b" ]]; then
    vec_dir="vectors/privacy/names/pii_varying__pronoun__v0_minimal"
  else
    vec_dir="vectors/privacy/names/pii_varying__pronoun__v0_minimal__${alias}"
  fi
  local layer_pad
  layer_pad=$(printf "%02d" "$layer")
  local vec_path="${vec_dir}/layer_${layer_pad}_norm.pt"
  if [[ ! -f "$vec_path" ]]; then
    echo "  # WARNING: vector missing at ${vec_path}"
    echo "  # Re-extract with:"
    echo "  #   python -m pipelines.extract_vectors --model ${alias} --only privacy --variant v0_minimal"
  fi
  echo "python -m pipelines.orthogonalize \\"
  echo "    --model ${alias} \\"
  echo "    --bootstrap-n ${BOOTSTRAP_N} \\"
  echo "    --names-vec ${vec_path}"
  echo
}

cat <<'BANNER'
================================================================================
Tier 4.2 — names register-control + bootstrap CIs
================================================================================
Goal:
  Re-run the orthogonalisation study on each model, but with v_names extracted
  from the formal-style v0_minimal names corpus instead of the deployed
  casual-style v1_multipronoun corpus. Bootstrap CIs (--bootstrap-n) quantify
  finite-sample noise around the joint-subspace OOD drop.

Output paths (per alias):
  results/{alias}/eval/privacy_orthogonalization__names_register_control.md
  results/outputs/{alias}/eval/privacy_orthogonalization__names_register_control.json
  results/figs/{alias}/orthogonalization__names_register_control/

Compare these against the deployed-style point estimate at:
  results/{alias}/eval/privacy_orthogonalization.md

Key comparison for the manuscript:
  - If joint-orth still drives v_names -> ~0 with the formal-style corpus,
    the audit's style-asymmetry confound is NOT load-bearing -> headline holds.
  - If joint-orth fails to suppress under formal-style v_names, the audit's
    concern is real -> headline weakens to a corpus-conditional finding.

Commands to run (on the GPU host):
================================================================================
BANNER

echo "# 1B — names L12"
print_cmd "llama-3-2-1b" 12

echo "# 8B — names L07"
print_cmd "llama-3-1-8b" 7

echo "# Qwen3-8B — names L09"
print_cmd "qwen-3-8b" 9

cat <<'FOOTER'
================================================================================
Notes:
  - --bootstrap-n=${BOOTSTRAP_N} resamples OOD prompts (NOT priv vectors) with
    replacement; CI is 5th–95th percentile of the per-resample drop rate.
  - Default --bootstrap-n=0 (no CI, legacy behaviour) when the flag is absent.
  - Override BOOTSTRAP_N via env var: BOOTSTRAP_N=200 ./scripts/run_names_register_control.sh
================================================================================
FOOTER
