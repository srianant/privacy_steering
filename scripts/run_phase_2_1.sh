#!/usr/bin/env bash
# Phase 2.1 multi-LLM batch runner — Llama-3.1-8B + Qwen3-8B
#
# Implements Batch B of the multi-LLM plan: HF prefetch → privacy + tone
# vector extraction → layer sweeps → vector_quality_check per-pii-config head-
# to-head. Each step writes a per-step log under logs/ and short-circuits
# if its output already exists, so re-running after a partial run resumes
# at the first missing step.
#
# Total wall-time on Apple M4 Max:
#   Llama-3.1-8B:  ~6–10 h   (model already cached locally)
#   Qwen3-8B-Base: ~7–11 h  (incl. ~10–30 min HF download)
# Both can run in the background; monitor logs/ for progress.
#
# Usage:
#   scripts/run_phase_2_1.sh              # both models, sequential
#   scripts/run_phase_2_1.sh llama-3-1-8b # one model only
#   scripts/run_phase_2_1.sh qwen-3-8b
#   scripts/run_phase_2_1.sh --skip-extract llama-3-1-8b   # skip CP2/CP3
#   scripts/run_phase_2_1.sh --dry-run llama-3-1-8b        # print, don't run
#
# Per-step exit on first failure. Each command is wrapped in `time`
# to capture wall-time; final summary printed at the end.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs

# Activate the project venv so the setuptools console scripts
# (extract-vectors, layer-sweep, vector-quality-check, hf, ...) resolve
# under nohup / cron / any non-interactive shell. PATH inheritance from
# the parent shell isn't enough — `nohup` strips most of it.
if [[ -f "$ROOT/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/.venv/bin/activate"
elif [[ -f "$ROOT/venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$ROOT/venv/bin/activate"
else
  echo "ERROR: no .venv or venv/ at $ROOT — please run \`pip install -e .\` first" >&2
  exit 2
fi

# Sanity check — the editable install must register the console scripts.
if ! command -v extract-vectors >/dev/null; then
  echo "ERROR: extract-vectors not on PATH after venv activation. The editable install" >&2
  echo "  may have failed. Re-run: pip install -e ." >&2
  exit 2
fi

# Force unbuffered stdout/stderr so per-layer progress markers stream into
# the per-step logs in real time. Without this, Python under `tee` uses
# block-buffered I/O (4–8 KB blocks), so a ~30-min sweep emits its first
# line only after model load and then nothing until the final flush.
export PYTHONUNBUFFERED=1

# ----------------------------------------------------------------------------
# Args
# ----------------------------------------------------------------------------

ALIASES=()
SKIP_EXTRACT=0
SKIP_TONE=0
DRY_RUN=0
while [[ $# -gt 0 ]]; do
  case $1 in
    --skip-extract)  SKIP_EXTRACT=1; shift ;;
    --skip-tone)     SKIP_TONE=1;    shift ;;
    --dry-run)       DRY_RUN=1;      shift ;;
    -h|--help)
      sed -n '1,30p' "$0" | grep '^#' | cut -c3-
      exit 0
      ;;
    llama-3-1-8b|qwen-3-8b) ALIASES+=("$1"); shift ;;
    *) echo "ERROR: unknown arg '$1'"; exit 2 ;;
  esac
done
if [[ ${#ALIASES[@]} -eq 0 ]]; then
  ALIASES=(llama-3-1-8b qwen-3-8b)
fi

# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------

log_step() {
  local label="$1"
  echo
  echo "========================================================================"
  echo "[$(date +'%H:%M:%S')] $label"
  echo "========================================================================"
}

run() {
  local label="$1"; shift
  local logfile="$1"; shift
  if [[ $DRY_RUN -eq 1 ]]; then
    echo "[dry-run] $label  →  $logfile"
    echo "[dry-run] cmd: $*"
    return
  fi
  log_step "$label  →  $logfile"
  echo "cmd: $*"
  # Note: previously wrapped with `/usr/bin/time -p`, but macOS /usr/bin/time
  # SIGBUSes when reaping large-RSS python children (~27 GB for Llama-3.1-8B
  # fp16); confirmed twice (canonical sweep 2026-04-29 PID 29131; phones
  # sweep 2026-04-30 PID 26442). The crash propagated through `set -euo
  # pipefail` and killed the runner before downstream steps. Replaced with
  # shell-level wall-clock timing; PIPESTATUS[0] preserves the python rc.
  local _t0
  _t0=$(date +%s)
  "$@" 2>&1 | tee -a "$logfile"
  local _rc=${PIPESTATUS[0]}
  echo "elapsed: $(( $(date +%s) - _t0 ))s  (rc=$_rc)"
  return $_rc
}

# Marker-file gate: skip a step if the marker exists.
gate() {
  local marker="$1"
  if [[ -e "$marker" ]]; then
    echo "[skip — already exists] $marker"
    return 1
  fi
  return 0
}

# ----------------------------------------------------------------------------
# Per-alias workflow
# ----------------------------------------------------------------------------

run_alias() {
  local alias="$1"
  local hf_id
  case "$alias" in
    llama-3-1-8b) hf_id="meta-llama/Llama-3.1-8B" ;;
    qwen-3-8b)    hf_id="Qwen/Qwen3-8B-Base" ;;
    *) echo "ERROR: unknown alias $alias"; exit 2 ;;
  esac

  # CP1 — HF prefetch (skip if already cached locally). Print the
  # HF-declared license tag before fetching so the user can sanity-check
  # against docs/LICENSES.md. Apache-2.0 / MIT pass silently; anything
  # else (Llama Community License, CC, custom) gets printed and waits 3s
  # so the user can spot it in interactive runs (the wait is a no-op
  # under nohup / unattended).
  local cache_marker="$HOME/.cache/huggingface/hub/models--${hf_id//\//--}/snapshots"
  if gate "$cache_marker"; then
    if [[ $DRY_RUN -eq 0 ]]; then
      local license
      license=$(/Users/admin/Code/privacy_steering/.venv/bin/python -c "
import sys
from huggingface_hub import HfApi
try:
    info = HfApi().model_info('$hf_id')
    print((info.card_data or {}).get('license', 'unknown') if info.card_data else 'unknown')
except Exception as e:
    print(f'<lookup-failed: {e}>')
" 2>&1 | tail -1)
      echo "[license check] $hf_id → license=$license  (see docs/LICENSES.md)"
      case "$license" in
        apache-2.0|mit) ;;  # permissive; proceed silently
        *) echo "  ⚠️  non-permissive license; verify usage rights before continuing"
           sleep 3 ;;
      esac
    fi
    run "CP1 [$alias] HF prefetch ($hf_id)" "logs/prefetch_${alias}.log" \
      hf download "$hf_id"
  fi

  if [[ $SKIP_EXTRACT -eq 0 ]]; then
    # CP2 — privacy vector extraction (4 variants per model)
    for variant in v0_minimal v1_rich v2_noisy v1_multipronoun; do
      local marker="vectors/privacy/addresses/pii_varying__pronoun__${variant}__${alias}"
      if gate "$marker"; then
        run "CP2 [$alias] extract-vectors --variant $variant" \
          "logs/extract_${alias}_${variant}.log" \
          extract-vectors --model "$alias" --variant "$variant"
      fi
    done

    if [[ $SKIP_TONE -eq 0 ]]; then
      # CP3 — tone vector extraction (per model — see committed_criteria.md §F)
      local tone_marker="vectors/tone/formality__${alias}"
      if gate "$tone_marker"; then
        run "CP3 [$alias] extract-vectors --variant tone" \
          "logs/extract_${alias}_tone.log" \
          extract-vectors --model "$alias" --variant tone
      fi
    fi
  fi

  # CP4a — Phase 2.1 canonical sweep (addresses + names)
  local sweep_md="results/layer_sweep__${alias}.md"
  if gate "$sweep_md"; then
    run "CP4a [$alias] layer-sweep canonical (addr+names)" \
      "logs/sweep_${alias}.log" \
      layer-sweep --model "$alias"
  fi

  # CP4b — Phase 1.1 phones-only sweep (replicates the 1B A3 outcome on 8B class)
  local phones_md="results/layer_sweep__${alias}__phones.md"
  if gate "$phones_md"; then
    run "CP4b [$alias] layer-sweep phones-only" \
      "logs/sweep_${alias}_phones.log" \
      layer-sweep --model "$alias" --pii-types phones
  fi

  # P1 — vector_quality_check per-pii-config (depends on the per-model profile TOML
  # being filled in from CP4 results; warn if the steering profile has only `untested`
  # hooks).
  local vqc_md="results/vector_quality_check__${alias}__per-pii-config.md"
  if gate "$vqc_md"; then
    run "P1 [$alias] vector-quality-check --mode per-pii-config" \
      "logs/vqc_${alias}_per_pii_config.log" \
      vector-quality-check --model "$alias" --mode per-pii-config || \
      echo "(non-fatal) per-pii-config needs config/profiles/${alias}.toml with cleanness-passing hooks; verify CP4a outcome before retrying"
  fi
}

# ----------------------------------------------------------------------------
# Drive
# ----------------------------------------------------------------------------

START_TS=$(date +%s)
echo "Phase 2.1 batch runner — aliases: ${ALIASES[*]}  (dry_run=$DRY_RUN  skip_extract=$SKIP_EXTRACT  skip_tone=$SKIP_TONE)"
for a in "${ALIASES[@]}"; do
  run_alias "$a"
done
END_TS=$(date +%s)
echo
echo "========================================================================"
echo "All done. Total wall-time: $(( (END_TS - START_TS) / 60 )) min"
echo "========================================================================"
echo "Next steps (manual):"
echo "  1. Inspect results/layer_sweep__{alias}{,__phones}.md per alias."
echo "  2. Update config/profiles/{alias}.toml with cleanness-passing hooks."
echo "  3. Re-run 'vector-quality-check --model {alias} --mode per-pii-config'"
echo "     (was tagged non-fatal above pending the steering-profile lock-in)."
echo "  4. Run 'tone-alpha-sweep --model qwen-3-8b' (then llama-3-1-8b if Qwen passes)."
echo "  5. Run 'audit.pii_specificity --model {alias}' for corpus-style robustness."
echo "  6. Run sae.probe / sae.umap_atlas per model (see M3_plan.md M.5–M.6)."
