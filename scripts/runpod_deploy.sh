#!/usr/bin/env bash
# Runpod pod bootstrap — bring a freshly-deployed pod to tmux-ready state.
#
# Idempotent: re-running it after partial completion is safe (each step
# checks existing state before acting).
#
# Captures the recovery sequence we ran manually after the 2026-05-03
# pod redeploy:
#   - apt deps (tmux, git-lfs, htop)
#   - venv at /root/.venv with the full ML stack + project editable install
#   - HF cache redirected to /workspace/hf_cache (persists across redeploys)
#   - HF_HUB_DISABLE_XET=1 (avoids hf_xet segfaults during model downloads)
#   - LFS pointer files smudged into real binaries
#   - Optionally logs in to HF if --hf-token is provided
#   - Verifies torch+cuda, console scripts, repo head
#
# Usage (from inside the pod, after `cd /workspace/privacy_steering`):
#   bash scripts/runpod_deploy.sh
#   bash scripts/runpod_deploy.sh --hf-token hf_xxxxxxxxxxxxxxxxxxxxxxx
#   HF_TOKEN=hf_xxxx bash scripts/runpod_deploy.sh   # env-var alternative
#
# After it finishes (when no token passed):
#   1. hf auth login         (interactive — paste your gated PAT)
#   2. tmux new -d -s ...    (launch your workload)
#
# Total time on a fresh /root: ~3-5 min (mostly the pip install + spaCy model).
#
# DISK REQUIREMENTS (HF cache is the dominant footprint):
#   • Single model at a time:      30 GB free on /root or /workspace
#   • Multi-model (1B + 8B + Qwen3): 60 GB free on /root or /workspace
#   • The script auto-picks whichever volume has more free space for HF_HOME
#     and warns if neither clears the 30 GB minimum.
#   • Tradeoff: /root is faster (overlay) but wiped on redeploy. /workspace
#     persists across redeploys but is a network volume (slightly slower I/O).
#
# RECOMMENDED Runpod pod spec:
#   • Container disk: 60 GB     (plenty for venv + HF cache + scratch)
#   • Network volume: 20 GB     (repo + LFS objects + activation caches)
#
# SECURITY NOTE: passing --hf-token on the command line leaves the token in
# shell history + `ps aux` for the duration of the script. For a shared pod
# or multi-user host, prefer the HF_TOKEN env-var form, or skip the flag and
# do `hf auth login` interactively after the script finishes.

set -Eeuo pipefail

# ---- arg parsing -----------------------------------------------------------
HF_TOKEN_ARG="${HF_TOKEN:-}"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --hf-token)
      [[ $# -ge 2 ]] || { echo "ERROR: --hf-token requires a value"; exit 2; }
      HF_TOKEN_ARG="$2"; shift 2 ;;
    --hf-token=*)
      HF_TOKEN_ARG="${1#*=}"; shift ;;
    -h|--help)
      sed -n '1,33p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *)
      echo "Unknown arg: $1 (try --help)"; exit 2 ;;
  esac
done

REPO_ROOT="${REPO_ROOT:-/workspace/privacy_steering}"
VENV_DIR="${VENV_DIR:-/root/.venv}"
# HF cache: defaults to auto (decided in step 5 based on which volume has more
# free space). Override via $HF_CACHE env var if you want a specific path.
HF_CACHE="${HF_CACHE:-auto}"

# ---- Minimum disk requirements (informational + warn) ---------------------
# Per-model HF cache footprint:
#   Llama-3.2-1B  ~3 GB
#   Llama-3.1-8B ~16 GB  (gated, fp16 weights)
#   Qwen3-8B-Base ~16 GB  (fp16 weights)
#   Llama-Scope SAEs ~4 GB
#   karvonen Qwen3 SAEs ~1 GB
# Working set when running multi-LLM: ~35 GB across models + SAEs.
# Repo + LFS + activation caches eats another ~10-20 GB on /workspace.
#
# Conservative recommendation: 60 GB on the volume that holds HF cache
# (whichever one we end up choosing). 20 GB at minimum if running one
# model at a time.
MIN_HF_VOLUME_GB="${MIN_HF_VOLUME_GB:-30}"
RECOMMENDED_HF_VOLUME_GB=60

# ---- error visibility ------------------------------------------------------
# - `set -e` exits on any unhandled error; `|| true` is used selectively below
#   for steps where a soft failure is genuinely OK (idempotent pre-checks).
# - The trap on ERR prints the failing command + line + tail of the transcript
#   so it's clear which step blew up.
# - Every step's stdout+stderr is teed to logs/runpod_deploy.log so the user
#   can scroll back even if their terminal got truncated.
mkdir -p "$REPO_ROOT/logs"
DEPLOY_LOG="$REPO_ROOT/logs/runpod_deploy.log"
exec > >(tee -a "$DEPLOY_LOG") 2>&1

CURRENT_STEP="(pre-init)"
STEP_T0=$(date +%s)
SCRIPT_T0=$(date +%s)

on_error() {
  local rc=$?
  local line=$1
  local cmd=$2
  echo
  echo "============================================================"
  echo "ERROR at step: $CURRENT_STEP"
  echo "  exit code:   $rc"
  echo "  line:        $line"
  echo "  command:     $cmd"
  echo "  full log:    $DEPLOY_LOG"
  echo
  echo "Last 20 lines of transcript:"
  tail -20 "$DEPLOY_LOG" 2>/dev/null
  echo "============================================================"
  exit $rc
}
trap 'on_error $LINENO "$BASH_COMMAND"' ERR

step() {
  # Mark step boundary, log elapsed for the previous step so user sees pacing.
  local prev_elapsed=$(( $(date +%s) - STEP_T0 ))
  if [[ "$CURRENT_STEP" != "(pre-init)" ]]; then
    echo "  ↳ $CURRENT_STEP done in ${prev_elapsed}s"
  fi
  CURRENT_STEP="$1"
  STEP_T0=$(date +%s)
  echo
  echo "[$(date +'%H:%M:%S')] $1"
}

echo "============================================================"
echo "Runpod pod bootstrap"
echo "  repo:        $REPO_ROOT"
echo "  venv:        $VENV_DIR"
echo "  HF cache:    $HF_CACHE  (auto = picked by free-disk in step 5)"
echo "  hf token:    $([ -n "$HF_TOKEN_ARG" ] && echo "(provided, ${#HF_TOKEN_ARG} chars)" || echo "(not provided — interactive login required after)")"
echo "  log:         $DEPLOY_LOG"
echo "  started:     $(date)"
echo
echo "  Min disk:    ${MIN_HF_VOLUME_GB}G free on HF cache volume (single model)"
echo "  Recommended: ${RECOMMENDED_HF_VOLUME_GB}G free (multi-model: 1B + 8B + Qwen3)"
echo "============================================================"

cd "$REPO_ROOT" || { echo "ERROR: $REPO_ROOT not found. Mount the network volume first."; exit 2; }

# ----------------------------------------------------------------
# 1. apt deps
# ----------------------------------------------------------------
step "[1/10] apt-get install: tmux, git-lfs, htop, rsync"
APT_NEEDED=()
command -v tmux    >/dev/null 2>&1 || APT_NEEDED+=("tmux")
command -v git-lfs >/dev/null 2>&1 || APT_NEEDED+=("git-lfs")
command -v htop    >/dev/null 2>&1 || APT_NEEDED+=("htop")
command -v rsync   >/dev/null 2>&1 || APT_NEEDED+=("rsync")
if [[ ${#APT_NEEDED[@]} -gt 0 ]]; then
  echo "  installing: ${APT_NEEDED[*]}"
  apt-get update
  apt-get install -y "${APT_NEEDED[@]}"
  git lfs install --system || echo "  (git-lfs install --system failed, may already be configured)"
else
  echo "  all present, skipping"
fi

# ----------------------------------------------------------------
# 2. venv
# ----------------------------------------------------------------
step "[2/10] Python venv at $VENV_DIR"
if [[ ! -f "$VENV_DIR/bin/activate" ]]; then
  echo "  creating venv (python3=$(which python3 || true), version=$(python3 --version 2>&1))"
  python3 -m venv "$VENV_DIR"
  echo "  created"
else
  echo "  exists, skipping creation"
fi
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
echo "  activated: $VIRTUAL_ENV"
echo "  upgrading pip..."
python -m pip install --upgrade pip 2>&1 | tail -3

# ----------------------------------------------------------------
# 3. project (editable) + ML stack
# ----------------------------------------------------------------
step "[3/10] pip install -e . + ML deps"
echo "  installing project (editable)..."
pip install -e . 2>&1 | tail -5
# Same stack as .github/workflows/test.yml + extras the runners need.
echo "  installing ML stack (torch / transformers / presidio / sae-lens / ...)"
pip install \
  torch \
  transformers \
  "presidio-analyzer[en_core_web_lg]" \
  rank_bm25 scipy scikit-learn \
  matplotlib pillow \
  datasets \
  tomli \
  sae-lens \
  umap-learn \
  pytest pytest-cov mypy 2>&1 | tail -10

# ----------------------------------------------------------------
# 4. spaCy en_core_web_lg (Presidio dep)
# ----------------------------------------------------------------
step "[4/10] spaCy en_core_web_lg"
if python -c "import spacy; spacy.load('en_core_web_lg')" 2>/dev/null; then
  echo "  already loadable, skipping download"
else
  echo "  downloading (≈400 MB)..."
  python -m spacy download en_core_web_lg 2>&1 | tail -5
fi

# ----------------------------------------------------------------
# 5. HF env: cache on /workspace, disable Xet (segfault workaround)
# ----------------------------------------------------------------
step "[5/10] HF env (auto-pick HF_HOME by free disk, HF_HUB_DISABLE_XET=1)"

# Auto-pick HF_HOME based on which volume has more free space.
# Candidate paths in priority order (most-free wins among those existing).
ROOT_AVAIL_GB=$(df -BG /root      2>/dev/null | awk 'NR==2 {gsub(/G/,"",$4); print $4}' || echo 0)
WS_AVAIL_GB=$(df -BG /workspace   2>/dev/null | awk 'NR==2 {gsub(/G/,"",$4); print $4}' || echo 0)
echo "  free space: /root=${ROOT_AVAIL_GB}G  /workspace=${WS_AVAIL_GB}G"

if [[ "$HF_CACHE" == "auto" ]]; then
  if (( ROOT_AVAIL_GB >= WS_AVAIL_GB )); then
    HF_CACHE="/root/.cache/huggingface"
    PICK_REASON="/root has more free space (${ROOT_AVAIL_GB}G ≥ /workspace ${WS_AVAIL_GB}G)"
  else
    HF_CACHE="/workspace/hf_cache"
    PICK_REASON="/workspace has more free space (${WS_AVAIL_GB}G > /root ${ROOT_AVAIL_GB}G)"
  fi
  echo "  HF_CACHE auto-picked: $HF_CACHE"
  echo "    reason: $PICK_REASON"
  echo "    trade-off: /root is faster but wiped on redeploy; /workspace persists."
else
  echo "  HF_CACHE forced via env: $HF_CACHE"
fi

# Disk-headroom warning: HF cache + working models eats ~30 GB minimum.
HF_DRIVE="$(df -BG "$(dirname "$HF_CACHE" 2>/dev/null || echo /)" 2>/dev/null | awk 'NR==2 {print $1}' || echo unknown)"
HF_DRIVE_AVAIL_GB=$(df -BG "$(dirname "$HF_CACHE")" 2>/dev/null | awk 'NR==2 {gsub(/G/,"",$4); print $4}' || echo 0)
if (( HF_DRIVE_AVAIL_GB < MIN_HF_VOLUME_GB )); then
  echo
  echo "  ⚠ WARNING: HF_CACHE volume ($HF_DRIVE) has only ${HF_DRIVE_AVAIL_GB}G free."
  echo "    Minimum required: ${MIN_HF_VOLUME_GB}G (one model at a time)"
  echo "    Recommended:      ${RECOMMENDED_HF_VOLUME_GB}G (multi-model work)"
  echo "    Free space first or redeploy with bigger disk to avoid mid-run quota errors."
  echo "    (Common: rm logs/*.log, git lfs prune, rm vectors/_activation_cache/*__last.pt)"
elif (( HF_DRIVE_AVAIL_GB < RECOMMENDED_HF_VOLUME_GB )); then
  echo
  echo "  ℹ note: HF_CACHE volume has ${HF_DRIVE_AVAIL_GB}G free (recommended ${RECOMMENDED_HF_VOLUME_GB}G+ for multi-model)."
fi

mkdir -p "$HF_CACHE"
# Persist for future shells (tmux subshells inherit from this).
# Wipe any stale HF_HOME line first so re-running the script always uses the
# current decision (in case ~/.bashrc still points at a prior pod's choice).
sed -i '/^export HF_HOME=/d; /^export HF_HUB_DISABLE_XET=/d' ~/.bashrc 2>/dev/null || true
{
  echo "export HF_HOME=$HF_CACHE"
  echo "export HF_HUB_DISABLE_XET=1"
} >> ~/.bashrc
echo "  added to ~/.bashrc (overwrites any prior entries; tmux subshells inherit)"

export HF_HOME="$HF_CACHE"
export HF_HUB_DISABLE_XET=1
python - <<'PY'
from huggingface_hub.constants import HF_HUB_CACHE
print(f"  HF_HUB_CACHE resolves to: {HF_HUB_CACHE}")
PY

# ----------------------------------------------------------------
# 6. HF auth (optional — only if --hf-token / HF_TOKEN was provided)
# ----------------------------------------------------------------
step "[6/10] HF auth"

# Helper: persist an HF token to ~/.bashrc so tmux subshells inherit it.
# transformers / huggingface_hub read HF_TOKEN env var first, then fall through
# to the on-disk token file. The file location moves with HF_HOME, so the env
# var is the most reliable surface for subprocess inheritance. Wipe any prior
# entry first so re-running the script always reflects the current token.
persist_hf_token_to_bashrc() {
  local token="$1"
  sed -i '/^export HF_TOKEN=/d' ~/.bashrc 2>/dev/null || true
  echo "export HF_TOKEN=$token" >> ~/.bashrc
  export HF_TOKEN="$token"
  echo "  ✓ HF_TOKEN exported to ~/.bashrc (tmux + script subshells inherit)"
}

if [[ -n "$HF_TOKEN_ARG" ]]; then
  # `hf auth login --token` is non-interactive and writes to ~/.cache/huggingface/
  # so both the new `hf` CLI and the older huggingface_hub Python lib pick it up.
  echo "  attempting non-interactive login..."
  if hf auth login --token "$HF_TOKEN_ARG" --add-to-git-credential 2>&1 | tail -3; then
    LOGIN_VIA="hf"
  elif huggingface-cli login --token "$HF_TOKEN_ARG" --add-to-git-credential 2>&1 | tail -3; then
    LOGIN_VIA="huggingface-cli"
  else
    echo "  ERROR: both hf and huggingface-cli login failed (token rejected? CLI not installed?)"
    exit 4
  fi
  echo "  used: $LOGIN_VIA"
  USERNAME="$(python -c 'from huggingface_hub import whoami; print(whoami()["name"])' 2>&1)"
  if [[ ! "$USERNAME" =~ ^[a-zA-Z0-9_-]+$ ]]; then
    echo "  ERROR: token written but whoami() failed:"
    echo "  $USERNAME"
    exit 4
  fi
  echo "  ✓ logged in as: $USERNAME"
  persist_hf_token_to_bashrc "$HF_TOKEN_ARG"
else
  # No token via flag — but maybe the user already ran `hf auth login` before.
  # If so, recover the token from the on-disk file and persist HF_TOKEN to
  # ~/.bashrc so subshells stop hitting "unauthenticated requests" warnings.
  EXISTING_TOKEN=""
  for cand in "$HF_HOME/token" ~/.cache/huggingface/token; do
    if [[ -f "$cand" ]]; then
      EXISTING_TOKEN="$(tr -d '\n\r' < "$cand")"
      [[ -n "$EXISTING_TOKEN" ]] && { echo "  found existing token at $cand"; break; }
    fi
  done
  if [[ -n "$EXISTING_TOKEN" ]] && python -c "from huggingface_hub import whoami; whoami()" >/dev/null 2>&1; then
    USERNAME="$(python -c 'from huggingface_hub import whoami; print(whoami()["name"])' 2>/dev/null)"
    echo "  ✓ already logged in as: $USERNAME (from on-disk token)"
    persist_hf_token_to_bashrc "$EXISTING_TOKEN"
  else
    echo "  no token provided and no existing login detected"
    echo "  run 'hf auth login' interactively after this script, then re-run this"
    echo "  script to persist HF_TOKEN to ~/.bashrc (or set HF_TOKEN env var manually)"
  fi
fi

# ----------------------------------------------------------------
# 7. LFS — smudge pointer files into real binaries
# ----------------------------------------------------------------
step "[7/10] git-lfs checkout"
# Working-tree files saved as 130-byte pointer files when /root LFS state is
# absent. `git lfs checkout` resolves pointers from the local cache (which
# lives on /workspace, so it persists across redeploys).
echo "  smudging LFS pointer files..."
git lfs checkout 2>&1 | tail -3 || echo "  (no LFS files to smudge or LFS cache empty)"
# Spot-check a known LFS file is real
SAMPLE_LFS="vectors/privacy/names/pii_varying__multi_pronoun__v1_multipronoun__llama-3-1-8b/layer_00_norm.pt"
if [[ -f "$SAMPLE_LFS" ]]; then
  SAMPLE_SIZE=$(stat -c '%s' "$SAMPLE_LFS" 2>/dev/null || stat -f '%z' "$SAMPLE_LFS" 2>/dev/null || echo "?")
  echo "  sample $SAMPLE_LFS = $SAMPLE_SIZE bytes (real binary if ≥1000; pointer if ≈130)"
fi

# ----------------------------------------------------------------
# 7. Verify torch + CUDA
# ----------------------------------------------------------------
step "[8/10] Verify torch + CUDA"
python - <<'PY'
import torch, sys
print(f"  python: {sys.version.split()[0]}")
print(f"  torch:  {torch.__version__}")
print(f"  cuda available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"  device: {torch.cuda.get_device_name(0)}")
    print(f"  vram:   {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
else:
    print("  WARNING: no CUDA — runs will fall back to CPU and be ~50× slower")
    sys.exit(5)
PY

# ----------------------------------------------------------------
# 8. Verify console scripts (project entry points)
# ----------------------------------------------------------------
step "[9/10] Console scripts"
EXPECTED=(extract-vectors layer-sweep vector-quality-check hybrid-steer sanity-check steer lora-finetune)
MISSING=()
for cmd in "${EXPECTED[@]}"; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "  ✓ $cmd  ($(command -v "$cmd"))"
  else
    MISSING+=("$cmd")
    echo "  ✗ $cmd MISSING"
  fi
done
if [[ ${#MISSING[@]} -gt 0 ]]; then
  echo "  ERROR: missing console scripts: ${MISSING[*]}"
  echo "         try: pip install -e ."
  exit 3
fi

# ----------------------------------------------------------------
# 9. Status summary
# ----------------------------------------------------------------
step "[10/10] Status summary"
echo "  HEAD:       $(git log --oneline -1)"
echo "  branch:     $(git rev-parse --abbrev-ref HEAD)"
echo "  /workspace: $(df -h /workspace | tail -1 | awk '{print $3 " used / " $2}')"
echo "  /root:      $(df -h /root      | tail -1 | awk '{print $3 " used / " $2}')"
echo "  GPU:        $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null || echo 'no nvidia-smi')"
echo "  venv:       $VIRTUAL_ENV"

# Final step boundary so the timing line for step 10 prints.
echo "  ↳ $CURRENT_STEP done in $(( $(date +%s) - STEP_T0 ))s"
TOTAL_ELAPSED=$(( $(date +%s) - SCRIPT_T0 ))

echo
echo "============================================================"
echo "Pod is tmux-ready. Total bootstrap time: ${TOTAL_ELAPSED}s"
echo "Full transcript: $DEPLOY_LOG"
echo
echo "Next:"
if [[ -z "$HF_TOKEN_ARG" ]]; then
  echo "  1. hf auth login           # paste gated PAT (Llama-3.1-8B is gated)"
  echo "  2. hf auth whoami          # verify"
  echo "  3. tmux new -d -s <name> '<command>'"
else
  echo "  1. tmux new -d -s <name> '<command>'   (HF auth already done above)"
fi
echo
echo "Reminder: HF_HOME and HF_HUB_DISABLE_XET are in ~/.bashrc, so new tmux"
echo "shells inherit them automatically. Source ~/.bashrc explicitly inside"
echo "tmux 'cmd' strings if you don't see them propagate (rare)."
echo "============================================================"
